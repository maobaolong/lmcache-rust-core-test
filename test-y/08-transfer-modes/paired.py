"""Matched #75 CLI reads on CPU with either inline transfer or named SHM."""

import concurrent.futures
import json
import os
import pathlib
import signal
import socket
import subprocess
import sys
import threading
import time
import urllib.request

import torch
from lmcache.v1.client.transport.grpc_impl.client import GrpcMultiprocessClient
from lmcache.v1.common.custom_types import (
    EngineType,
    IPCCacheServerKey,
    RegisterEngineDrivenContextPayload,
)
from lmcache.v1.common.token_hasher import TokenHasher
from lmcache.v1.platform.base.event_ipc import get_event_ipc_backend
from lmcache.v1.platform.devices.cpu.shm import migrate_to_shm_and_wrap
from lmcache.v1.transport.tensor_wire import decode_tensors, encode_tensors


def port(exclude=None):
    for _ in range(100):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            candidate = s.getsockname()[1]
            if candidate != exclude and not os.path.lexists(
                f"/dev/shm/lmcache_fd_{candidate}.sock"
            ):
                return candidate
    raise RuntimeError("No unused port and FD channel pair")


def bench(backend, repeat, sizes, round_id, protocol, mode, workers):
    inline = protocol == "engine_driven"
    assert protocol in ("engine_driven", "lmcache_driven")
    assert mode in ("hash", "token")
    affinity = sorted(os.sched_getaffinity(0))
    assert affinity == list(range(44, 52))
    grpc = port()
    http = port(grpc)
    pool = dict(type="DRAM", tag="test", size_gb=0.1, use_lazy=False)
    if backend != "python":
        pool.update(implementation="rust")
    args = []
    if backend == "full":
        pool.update(eviction_implementation="rust")
        args = ["--storage-controllers", "rust", "--storage-manager", "rust"]
        args.append("--native-request-keys")
    if mode == "hash":
        args += ["--kv-event-log-size", "0", "--disable-logging"]
    cmd = [
        sys.executable,
        "-m",
        "lmcache.cli.main",
        "server",
        "--host",
        "127.0.0.1",
        "--http-host",
        "127.0.0.1",
        "--http-port",
        str(http),
        "--port",
        str(grpc),
        "--supported-transfer-mode",
        protocol,
        "--chunk-size",
        "8",
        "--eviction-policy",
        "LRU",
        "--l1-manager",
        json.dumps(pool),
        "--disable-metrics",
        "--disable-grpc-metrics",
        *args,
    ]
    name = f"{backend}-{round_id}-{protocol}"
    with open(name + ".log", "w") as log:
        proc = subprocess.Popen(
            cmd,
            stdout=log,
            stderr=subprocess.STDOUT,
            env={
                **os.environ,
                "LMCACHE_TRACK_USAGE": "false",
                "CUDA_VISIBLE_DEVICES": "",
            },
        )
    c = GrpcMultiprocessClient(f"grpc://127.0.0.1:{grpc}")
    try:
        for i in range(120):
            if proc.poll() is not None:
                raise RuntimeError(open(name + ".log").read()[-1400:])
            try:
                status = json.load(
                    urllib.request.urlopen(f"http://127.0.0.1:{http}/status", timeout=2)
                )
                if c.ping(1).result(2):
                    break
            except (OSError, TimeoutError, ConnectionError):
                time.sleep(0.25)
        else:
            raise RuntimeError("startup timeout")
        pathlib.Path(name + ".status").write_text(json.dumps(status, indent=2))
        pool_status = status["storage_manager"]["l1_managers"]["test"]
        assert pool_status.get("implementation", "python") == (
            "python" if backend == "python" else "rust"
        )

        sm = status["storage_manager"]
        assert sm.get("implementation", "python") == (
            "rust" if backend == "full" else "python"
        ), sm
        assert status["is_healthy"] and status["chunk_size"] == 8
        assert sorted(os.sched_getaffinity(proc.pid)) == affinity
        for controller in ("store_controller", "prefetch_controller"):
            assert sm[controller].get("implementation", "python") == (
                "rust" if backend == "full" else "python"
            )
        assert sm["l1_eviction_controller"].get(
            "eviction_implementation", "python"
        ) == ("rust" if backend == "full" else "python")
        dev = torch.device("cpu")
        events = get_event_ipc_backend(dev)
        event = events.create_event(dev)
        event.record()
        handle = events.export_event(event, dev)

        def complete(future):
            h, ok = future.result(30)
            assert ok and h, (ok, h)
            events.synchronize_event(events.import_event(h, dev), dev)

        stride = 2 * max(sizes)
        layers = [
            torch.zeros(2, stride * workers, 4, 2, 8, dtype=torch.float32)
            for _ in range(2)
        ]
        if inline:
            payload = RegisterEngineDrivenContextPayload(
                instance_id=1,
                model_name="m",
                world_size=1,
                block_size=4,
                num_layers=2,
                hidden_dim_size=16,
                dtype_str="float32",
                use_mla=False,
                chunk_size=8,
                num_physical_slots=8,
            )
            c.register_kv_cache_engine_driven_context(payload).result(30)
        else:
            wrappers = [migrate_to_shm_and_wrap(t) for t in layers]
            c.register_kv_cache(
                1, wrappers, "m", 1, EngineType.VLLM, {"kv_layout": "NHD"}, [], None, 8
            ).result(30)

        def drain():
            deadline = time.monotonic() + 8
            while True:
                with urllib.request.urlopen(
                    f"http://127.0.0.1:{http}/status", timeout=5
                ) as r:
                    st = json.load(r)
                l1 = st["storage_manager"]["l1_managers"]["test"]
                if not any(
                    [
                        l1["read_locked_count"],
                        l1["write_locked_count"],
                        l1["staging_object_count"],
                        st["active_sessions"],
                        st["active_prefetch_jobs"],
                    ]
                ):
                    return st
                if time.monotonic() > deadline:
                    raise RuntimeError(st)
                time.sleep(0.01)

        for size in sizes:
            count = size * 2
            ids = [list(range(count))]
            expected = [
                torch.arange(2 * count * 4 * 16, dtype=torch.float32).reshape(
                    2, count, 4, 2, 8
                )
                + 1
                + idx * 1000000
                for idx in range(2)
            ]
            # [K/V, layer, token, hidden] is the inline representation of the same pages.
            chunks = list(
                torch.stack(expected, dim=1)
                .view(2, 2, size, 8, 16)
                .permute(2, 0, 1, 3, 4)
                .contiguous()
                .unbind()
            )
            for t, ref in zip(layers, expected):
                t[:, :count].copy_(ref)
            tokens = [size] * (size * 8)
            hashes = TokenHasher(
                chunk_size=8, hash_algorithm="blake3"
            ).compute_chunk_hashes(tokens)

            def key(rid):
                fn = (
                    IPCCacheServerKey.from_token_ids
                    if mode == "token"
                    else IPCCacheServerKey.from_chunk_hashes
                )
                return fn(
                    "m",
                    1,
                    0,
                    tokens if mode == "token" else hashes,
                    start=0,
                    end=size * 8,
                    request_id=rid,
                )

            k = key(f"store-{size}")
            if inline:
                c.prepare_store(k, 1).result(30)
                assert c.commit_store(k, 1, encode_tensors(chunks)).result(30)
            else:
                complete(c.store(k, 1, ids, handle))
            c.end_session(k.request_id).result(15)
            drain()
            barrier = threading.Barrier(workers, timeout=90)

            def request(w):
                dest = [t[:, stride * w : stride * w + count] for t in layers]
                blocks = [list(range(stride * w, stride * w + count))]
                rows = []
                for j in range(repeat + 8):
                    for t in dest:
                        t.fill_(-1)
                    k = key(f"read-{size}-{w}-{j}")
                    if j == 8:
                        barrier.wait()
                    ts = time.perf_counter_ns()
                    c.lookup(k.no_worker_id_version(), 1).result(30)
                    hits = c.wait_prefetch_status(k.request_id, 5.0).result(30)
                    lookup = time.perf_counter_ns()
                    assert hits == size * 8, (size, hits)
                    if inline:
                        page = c.prepare_retrieve(k, 1).result(30)
                        assert page.success
                        output = decode_tensors(
                            page.data,
                            expected_shape=chunks[0].shape,
                            expected_dtype=chunks[0].dtype,
                            expected_count=size,
                        )
                        assert c.commit_retrieve(k, 1).result(30)
                    else:
                        complete(c.retrieve(k, 1, blocks, handle, 0))
                    c.end_session(k.request_id).result(30)
                    end = time.perf_counter_ns()
                    if inline:
                        assert all(
                            torch.equal(a, b)
                            for a, b in zip(output, chunks, strict=True)
                        )
                    else:
                        assert all(
                            torch.equal(a, b)
                            for a, b in zip(dest, expected, strict=True)
                        )
                    if j >= 8:
                        rows.append([ts, lookup, end])
                return rows

            if workers == 1:
                rows = [request(0)]
            else:
                with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
                    rows = list(ex.map(request, range(workers)))
            after = drain()
            final = after["storage_manager"]["l1_managers"]["test"]
            print(
                json.dumps(
                    dict(
                        protocol=protocol,
                        cpus=affinity,
                        pool=pool_status.get("implementation", "python"),
                        read_locks=final["read_locked_count"],
                        write_locks=final["write_locked_count"],
                        sessions=after["active_sessions"],
                        jobs=after["active_prefetch_jobs"],
                        backend=backend,
                        trial=round_id,
                        chunks=size,
                        workers=workers,
                        mode=mode,
                        samples=rows,
                    )
                ),
                flush=True,
            )
        if inline:
            c.unregister_kv_cache_engine_driven_context(1).result(30)
        else:
            c.unregister_kv_cache(1).result(30)
    finally:
        c.close()
        if proc.poll() is None:
            proc.send_signal(signal.SIGINT)
            try:
                proc.wait(timeout=25)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
                raise
            assert proc.returncode in (0, 130, -2), proc.returncode


if __name__ == "__main__":
    assert __debug__ and torch.version.cuda is None and not torch.cuda.is_available()
    assert (
        os.environ["CUDA_VISIBLE_DEVICES"] == ""
        and os.environ["NVIDIA_VISIBLE_DEVICES"] == "void"
    )
    mode, workers, repeat, order = sys.argv[1:5]
    for k, backend in enumerate(sys.argv[5:]):
        for direction in order:
            protocol = {"E": "engine_driven", "L": "lmcache_driven"}[direction]
            print(
                time.time_ns(), backend, protocol, "start", flush=True, file=sys.stderr
            )
            bench(backend, int(repeat), [4, 128, 512], k, protocol, mode, int(workers))
            print(time.time_ns(), backend, protocol, "end", flush=True, file=sys.stderr)
