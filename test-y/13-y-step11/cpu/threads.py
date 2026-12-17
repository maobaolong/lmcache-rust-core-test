"""Use independent clients so there is no shared Rust registry lock across workers."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import json
import time
from lmcache.v1.distributed import _rust_core as r

for size in [16, 128, 512, 2048]:
    hashes = [i.to_bytes(32, "little") for i in range(size)]
    calls = max(100, 600000 // size)
    for op in ["select", "matches", "has_duplicates", "is_evictable", "touch_policy"]:
        for clients in [1, 4]:
            barrier = Barrier(clients, timeout=15)

            def run(i):
                a, b = [r.ObjectKeyBatch(hashes, [0], "model") for _ in range(2)]
                pos = list(range(size))
                core = r.RustDramL1(size * 4096, external=True, eviction="rust")
                handles = [
                    h
                    for _, h in core.reserve_write(
                        a, 4, [False] * size, layout=object()
                    )
                ]
                assert all(handles)
                core.finish_write(a, handles)
                assert all(h is not None for _, h in core.reserve_read(a))
                f = dict(
                    select=lambda: a.select(pos),
                    matches=lambda: a.matches(b),
                    has_duplicates=a.has_duplicates,
                    is_evictable=lambda: core.is_evictable(a),
                    touch_policy=lambda: core.touch_policy_keys(a),
                )[op]
                for _ in range(32):
                    f()
                barrier.wait()
                start = time.monotonic_ns()
                for _ in range(calls):
                    f()
                return start, time.monotonic_ns()

            with ThreadPoolExecutor(max_workers=clients) as p:
                times = list(p.map(run, range(clients)))
            print(
                json.dumps(
                    dict(op=op, clients=clients, size=size, calls=calls, times=times)
                ),
                flush=True,
            )
