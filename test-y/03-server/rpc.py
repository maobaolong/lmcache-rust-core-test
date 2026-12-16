"""Exercise the installed server CLI with real gRPC traffic over loopback (CPU)."""

import json, time, statistics, signal, socket, sys, os, subprocess, urllib.request, pathlib
import torch
from lmcache.v1.common.custom_types import (
    IPCCacheServerKey,
    RegisterEngineDrivenContextPayload,
)
from lmcache.v1.client.transport.grpc_impl.client import GrpcMultiprocessClient
from lmcache.v1.transport.tensor_wire import encode_tensors, decode_tensors


def port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def bench(backend, repeat, sizes, round_id):
    grpc, http = port(), port()
    pool = dict(type="DRAM", tag="test", size_gb=0.1, use_lazy=False)
    if backend != "python":
        pool.update(implementation="rust")
    args = []
    if backend == "full":
        pool.update(eviction_implementation="rust")
        args = ["--storage-controllers", "rust", "--storage-manager", "rust"]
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
        "engine_driven",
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
    name = f"{backend}-{round_id}"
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
            if proc.poll() != None:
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
        c.register_kv_cache_engine_driven_context(payload).result(10)
        for size in sizes:
            tensors = [torch.full((2, 2, 8, 16), float(k + 1)) for k in range(size)]
            key = lambda rid: IPCCacheServerKey.from_token_ids(
                "m", 1, 0, [size] * (size * 8), start=0, end=size * 8, request_id=rid
            )
            k = key("store" + str(size))
            c.prepare_store(k, 1).result(10)
            assert c.commit_store(k, 1, encode_tensors(tensors)).result(10)
            c.end_session(k.request_id).result(10)
            rows = []
            for j in range(repeat + 8):
                k = key(f"read-{size}-{j}")
                ts = time.perf_counter_ns()
                c.lookup(k.no_worker_id_version(), 1).result(10)
                hits = c.wait_prefetch_status(k.request_id, 5.0).result(10)
                lookup = time.perf_counter_ns()
                assert hits == 8 * size, (size, hits)
                page = c.prepare_retrieve(k, 1).result(10)
                assert page.success
                decoded = decode_tensors(
                    page.data,
                    expected_shape=tensors[0].shape,
                    expected_dtype=tensors[0].dtype,
                    expected_count=size,
                )
                assert c.commit_retrieve(k, 1).result(10)
                c.end_session(k.request_id).result(10)
                end = time.perf_counter_ns()
                assert all(
                    torch.equal(a, b) for a, b in zip(decoded, tensors, strict=True)
                )
                if j >= 8:
                    rows.append([(lookup - ts) / 1e6, (end - ts) / 1e6])
            with urllib.request.urlopen(
                f"http://127.0.0.1:{http}/status", timeout=10
            ) as response:
                after = json.load(response)
            final = after["storage_manager"]["l1_managers"]["test"]
            assert (
                final["read_locked_count"]
                == final["write_locked_count"]
                == final["staging_object_count"]
                == 0
            ), final
            assert after["active_sessions"] == after["active_prefetch_jobs"] == 0, after
            print(
                json.dumps(
                    dict(
                        pool=pool_status.get("implementation", "python"),
                        read_locks=final["read_locked_count"],
                        write_locks=final["write_locked_count"],
                        sessions=after["active_sessions"],
                        jobs=after["active_prefetch_jobs"],
                        backend=backend,
                        trial=round_id,
                        chunks=size,
                        medians=list(map(statistics.median, zip(*rows))),
                        samples=rows,
                    )
                ),
                flush=True,
            )
        c.unregister_kv_cache_engine_driven_context(1).result(10)
    finally:
        c.close()
        if proc.poll() == None:
            proc.send_signal(signal.SIGINT)
            try:
                proc.wait(timeout=25)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
                raise
            assert proc.returncode in (0, 130, -2), proc.returncode


if __name__ == "__main__":
    assert torch.version.cuda is None
    for k, backend in enumerate(sys.argv[3:]):
        bench(backend, int(sys.argv[1]), list(map(int, sys.argv[2].split(","))), k)
