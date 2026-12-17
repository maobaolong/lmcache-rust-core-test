"""Alternate production LMCache transfer contexts through GPU completion."""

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
from lmcache.v1.common.custom_types import IPCCacheServerKey
from lmcache.v1.common.token_hasher import TokenHasher
from lmcache.v1.platform.fd_channel import fd_channel_path
from lmcache.v1.client.worker_transfer import create_transfer_context
from lmcache.v1.client.transfer_context.inline import EngineDrivenContextInline
from lmcache.v1.distributed import _rust_core
from lmcache import cuda_ops

MODEL = "Qwen/Qwen3-8B"
CHUNK = 256
BLOCK = 16
BPC = CHUNK // BLOCK
SIZES = (1, 4, 16)
STRIDE = max(SIZES) * BPC
clock = time.perf_counter_ns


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


def bench(backend, round_id, protocol, mode, smoke):
    inline = protocol == "engine_driven"
    assert protocol in ("engine_driven", "lmcache_driven")
    assert mode in ("hash", "token")
    affinity = sorted(os.sched_getaffinity(0))
    assert affinity == list(range(80, 88))
    grpc = port()
    http = port(grpc)
    pool = dict(type="DRAM", tag="test", size_gb=4.0, use_lazy=False)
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
        "--grpc-server-mode",
        "aio",
        "--supported-transfer-mode",
        protocol,
        "--chunk-size",
        str(CHUNK),
        "--eviction-policy",
        "LRU",
        "--l1-manager",
        json.dumps(pool),
        "--disable-metrics",
        "--disable-grpc-metrics",
        *args,
    ]
    name = f"{mode}-{backend}-{round_id}-{protocol}"
    with open(name + ".log", "w") as log:
        proc = subprocess.Popen(
            cmd,
            stdout=log,
            stderr=subprocess.STDOUT,
            env={
                **os.environ,
                "LMCACHE_TRACK_USAGE": "false",
                "CUDA_VISIBLE_DEVICES": "0",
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
        assert status["is_healthy"] and status["chunk_size"] == CHUNK
        assert sorted(os.sched_getaffinity(proc.pid)) == affinity
        for controller in ("store_controller", "prefetch_controller"):
            assert sm[controller].get("implementation", "python") == (
                "rust" if backend == "full" else "python"
            )
        assert sm["l1_eviction_controller"].get(
            "eviction_implementation", "python"
        ) == ("rust" if backend == "full" else "python")
        cfg = json.loads(pathlib.Path("/bench/model.json").read_text())
        layers, heads, width = [
            cfg[k] for k in ("num_hidden_layers", "num_key_value_heads", "head_dim")
        ]
        assert (layers, heads, width, cfg["torch_dtype"]) == (36, 8, 128, "bfloat16")
        shape = (2, 1 + 4 * STRIDE, BLOCK, heads, width)
        kv = {
            f"model.layers.{i}.self_attn": torch.empty(
                shape, device="cuda", dtype=torch.bfloat16
            )
            for i in range(layers)
        }
        ctx = create_transfer_context(
            kv,
            instance_id=1,
            req_client=c,
            mode=protocol,
            fd_channel_path=fd_channel_path(grpc),
        )
        ctx.register(
            kv,
            MODEL,
            1,
            BPC,
            90,
            layout_hints={"kv_layout": "NHD"},
            lmcache_chunk_tokens=CHUNK,
        )
        if inline:
            assert isinstance(ctx.engine_driven_context, EngineDrivenContextInline)
        else:
            assert type(ctx).__name__ == "LMCacheDrivenTransferContext"

        def complete(f):
            assert f.result(90)
            if not inline:
                assert f.event_ is not None
            torch.cuda.synchronize()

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

        for size in SIZES:
            count = size * BPC
            torch.cuda.manual_seed(7788 + size)
            refs = [
                torch.randn(
                    (2, count, BLOCK, heads, width), device="cuda", dtype=torch.bfloat16
                )
                for _ in kv
            ]
            for t, r in zip(kv.values(), refs, strict=True):
                t[:, 1 : 1 + count].copy_(r)
            tokens = [(i * 37 + size) % 150000 for i in range(size * CHUNK)]
            hashes = TokenHasher(
                chunk_size=CHUNK, hash_algorithm="blake3"
            ).compute_chunk_hashes(tokens)

            def key(rid,tokens=tokens,hashes=hashes):
                fn = (
                    IPCCacheServerKey.from_token_ids
                    if mode == "token"
                    else IPCCacheServerKey.from_chunk_hashes
                )
                return fn(
                    MODEL,
                    1,
                    0,
                    tokens if mode == "token" else hashes,
                    start=0,
                    end=size * CHUNK,
                    request_id=rid,
                )

            k = key(f"store-{size}")
            torch.cuda.synchronize()
            complete(
                ctx.submit_store(
                    k.request_id,
                    k,
                    kv,
                    [list(range(1, 1 + count))],
                    ctx.create_recorded_event(),
                    BPC,
                )
            )
            c.end_session(k.request_id).result(60)
            drain()
            for workers in ([1] if backend == "rust" else [1, 4]):
                warm = 1 if smoke else (2 if workers == 1 else 1)
                repeat = (
                    1
                    if smoke
                    else (
                        {1: 16, 4: 8, 16: 4} if workers == 1 else {1: 5, 4: 3, 16: 2}
                    )[size]
                )
                barrier = threading.Barrier(workers, timeout=100)

                def request(w):
                    torch.cuda.set_device(0)
                    first = 1 + w * STRIDE
                    blocks = [list(range(first, first + count))]
                    dest = [t[:, first : first + count] for t in kv.values()]
                    rows = []
                    for j in range(warm + repeat):
                        for t in dest:
                            t.fill_(float("nan"))
                        torch.cuda.synchronize()
                        k = key(f"read-{size}-{workers}-{w}-{j}")
                        if j in (0, warm):
                            barrier.wait()
                        ts = clock()
                        c.lookup(k.no_worker_id_version(), 1).result(90)
                        hits = c.wait_prefetch_status(k.request_id, 30.0).result(90)
                        lookup = clock()
                        assert hits == size * CHUNK, (hits, size)
                        event = ctx.create_recorded_event()
                        complete(
                            ctx.submit_retrieve(
                                k.request_id, k, kv, blocks, event, BPC, 0
                            )
                        )
                        gpu = clock()
                        c.end_session(k.request_id).result(90)
                        end = clock()
                        assert all(
                            torch.equal(t, r) for t, r in zip(dest, refs, strict=True)
                        ), (size, w, j)
                        if j >= warm:
                            rows.append([ts, lookup, gpu, end])
                    return rows

                with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
                    rows = list(pool.map(request, range(workers)))
                drain()
                print(
                    json.dumps(
                        dict(
                            backend=backend,
                            phase=mode,
                            protocol=protocol,
                            round=round_id,
                            chunks=size,
                            workers=workers,
                            warmup=warm,
                            cpus=affinity,
                            context=type(ctx).__name__,
                            bytes=size * CHUNK * layers * heads * width * 2 * 2,
                            verified=True,
                            samples=rows,
                        )
                    ),
                    flush=True,
                )
            # A different prefix and payload per sender. Reset the entire L1
            # before each wave, then check every published byte via a fresh read.
            for workers in (1, 4):
                repeats = 1 if smoke else ({1: 10, 4: 6, 16: 4} if workers == 1 else {1: 5, 4: 3, 16: 2})[size]
                times = [[] for _ in range(workers)]
                barrier = threading.Barrier(workers, timeout=100)
                def write(w):
                    torch.cuda.set_device(0)
                    first = 1 + w * STRIDE
                    blocks = [list(range(first, first + count))]
                    dest = [t[:, first:first+count] for t in kv.values()]
                    prefix = [20000 + w + j * 8] + tokens[1:]
                    digests = TokenHasher(chunk_size=CHUNK, hash_algorithm="blake3").compute_chunk_hashes(prefix)
                    k = key(f"put-{size}-{workers}-{j}-{w}", prefix, digests)
                    marker = w + 8 * j + 1
                    for t,r in zip(dest,refs,strict=True):
                        t.copy_(r)
                    dest[0][0,0,0,0,0] = marker
                    torch.cuda.synchronize()
                    event = ctx.create_recorded_event()
                    barrier.wait()
                    t0 = clock()
                    future = ctx.submit_store(k.request_id, k, kv, blocks, event, BPC)
                    t1 = clock()
                    complete(future)
                    t2 = clock()
                    c.end_session(k.request_id).result(90)
                    t3 = clock()
                    if j: times[w].append([t0,t1,t2,t3])
                    return key(f"verify-{size}-{workers}-{j}-{w}",prefix,digests),dest,blocks,marker
                with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
                    for j in range(1+repeats):
                        with urllib.request.urlopen(f"http://127.0.0.1:{http}/cache/clear", data=b"", timeout=20) as resp:
                            assert json.load(resp)["status"]=="ok"
                        drain()
                        written=list(pool.map(write,range(workers)))
                        ctx.flush_inflight_stores()
                        drain()
                        for k,dest,blocks,marker in written:
                            for t in dest:t.fill_(float("nan"))
                            torch.cuda.synchronize()
                            c.lookup(k.no_worker_id_version(),1).result(90)
                            assert c.wait_prefetch_status(k.request_id,30.0).result(90)==size*CHUNK
                            complete(ctx.submit_retrieve(k.request_id,k,kv,blocks,ctx.create_recorded_event(),BPC,0))
                            c.end_session(k.request_id).result(90)
                            assert dest[0][0,0,0,0,0].item()==marker
                            dest[0][0,0,0,0,0]=refs[0][0,0,0,0,0]
                            assert all(torch.equal(t,r) for t,r in zip(dest,refs,strict=True))
                        drain()
                print(json.dumps(dict(backend=backend,phase=mode,protocol=protocol,op="write",round=round_id,chunks=size,workers=workers,warmup=1,cpus=affinity,context=type(ctx).__name__,bytes=size*CHUNK*layers*heads*width*2*2,verified=True,samples=times)),flush=True)
            refs.clear()
        ctx.flush_inflight_stores()
        fut = ctx.unregister()
        if fut is not None:
            fut.result(60)
        ctx.close()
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
    assert (
        __debug__
        and torch.cuda.device_count() == 1
        and torch.cuda.get_device_capability(0) == (9, 0)
    )
    assert "H200" in torch.cuda.get_device_name(0)
    assert all(x.__file__.startswith("/bench/src/") for x in (_rust_core, cuda_ops))
    trial, mode, backend, order = sys.argv[1:5]
    for direction in order:
        protocol = {"E": "engine_driven", "L": "lmcache_driven"}[direction]
        print(
            time.time_ns(),
            trial,
            mode,
            backend,
            protocol,
            "start",
            file=sys.stderr,
            flush=True,
        )
        bench(backend, int(trial), protocol, mode, "smoke" in sys.argv)
        print(
            time.time_ns(),
            trial,
            mode,
            backend,
            protocol,
            "end",
            file=sys.stderr,
            flush=True,
        )
