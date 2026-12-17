"""Exercise the installed server CLI with real gRPC traffic over loopback (CPU)."""

import json, time, statistics, signal, socket, sys, os, subprocess, urllib.request, pathlib
import torch
from lmcache.v1.common.custom_types import (
    IPCCacheServerKey,
    EngineType,
)
from lmcache.v1.client.transport.grpc_impl.client import GrpcMultiprocessClient
from lmcache.v1.platform.devices.cpu.shm import migrate_to_shm_and_wrap
from lmcache.v1.platform.devices.cpu.stub_cpu_device import StubEvent
from lmcache.v1.platform.posix_shm import shm_unlink


def port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def bench(backend, repeat, sizes, round_id):
    wrappers = []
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
        "lmcache_driven",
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
        # Two layers, K and V, two four-token blocks per chunk, one head.
        buffers = [torch.zeros((2, max(sizes)*2, 4, 1, 16), dtype=torch.float32)
                   for _ in range(2)]
        for tensor in buffers:
            wrappers.append(migrate_to_shm_and_wrap(tensor))
        c.register_kv_cache(1, wrappers, "m", 1, EngineType.VLLM, {"kv_layout":"NHD"},
                            [], None, 8).result(10)
        event = StubEvent().ipc_handle()
        for size in sizes:
            blocks = [list(range(size * 2))]
            tensors = [layer[:, :size*2] for layer in buffers]
            for layer, tensor in enumerate(tensors):
                tensor.copy_(torch.arange(tensor.numel(), dtype=torch.float32).view_as(tensor) + layer + 1)
            expected = [tensor.clone() for tensor in tensors]
            key = lambda rid: IPCCacheServerKey.from_token_ids(
                "m", 1, 0, [size] * (size * 8), start=0, end=size * 8, request_id=rid
            )
            k = key("store" + str(size))
            stored = c.store(k, 1, blocks, event).result(15)
            assert stored[1], stored
            c.end_session(k.request_id).result(10)
            # Wait for asynchronous device completion callbacks outside timing.
            drain_start = time.perf_counter_ns()
            while True:
                with urllib.request.urlopen(
                    f"http://127.0.0.1:{http}/status", timeout=10
                ) as response:
                    after = json.load(response)
                final = after["storage_manager"]["l1_managers"]["test"]
                if not any([final["read_locked_count"], final["write_locked_count"],
                            final["staging_object_count"], after["active_sessions"],
                            after["active_prefetch_jobs"]]):
                    break
                if time.perf_counter_ns() - drain_start > 5_000_000_000:
                    break
                time.sleep(.005)
            assert final["write_locked_count"] == final["staging_object_count"] == 0
            rows = []
            for j in range(repeat + 8):
                k = key(f"read-{size}-{j}")
                for tensor in tensors:
                    tensor.zero_()
                ts = time.perf_counter_ns()
                c.lookup(k.no_worker_id_version(), 1).result(10)
                hits = c.wait_prefetch_status(k.request_id, 5.0).result(10)
                lookup = time.perf_counter_ns()
                assert hits == 8 * size, (size, hits)
                status = c.retrieve(k, 1, blocks, event, 0).result(15)
                assert status[1], status
                c.end_session(k.request_id).result(10)
                end = time.perf_counter_ns()
                for a,b in zip(expected, tensors, strict=True):
                    assert torch.equal(a, b), (size, j, int((a!=b).sum()), a.flatten()[:4], b.flatten()[:4])
                if j >= 8:
                    rows.append([(lookup - ts) / 1e6, (end - ts) / 1e6])
            # Wait for asynchronous device completion callbacks outside timing.
            drain_start = time.perf_counter_ns()
            while True:
                with urllib.request.urlopen(
                    f"http://127.0.0.1:{http}/status", timeout=10
                ) as response:
                    after = json.load(response)
                final = after["storage_manager"]["l1_managers"]["test"]
                if not any([final["read_locked_count"], final["write_locked_count"],
                            final["staging_object_count"], after["active_sessions"],
                            after["active_prefetch_jobs"]]):
                    break
                if time.perf_counter_ns() - drain_start > 5_000_000_000:
                    break
                time.sleep(.005)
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
                        drain_ms=(time.perf_counter_ns() - drain_start)/1e6,
                        staging=final['staging_object_count'],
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
        c.unregister_kv_cache(1).result(10)
    finally:
        for wrapper in wrappers:
            shm_unlink(wrapper.shm_name)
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
