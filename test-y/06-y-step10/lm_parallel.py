"""Four sessions concurrently retrieve into disjoint blocks of one registration."""
from pathlib import Path

src = Path("lm_driven.py").read_text()
src = src.replace("max(sizes)*2,", "max(sizes)*2*4,")
i = src.index("            rows = []")
j = src.index("            # Wait for asynchronous", i)
k = src.index("            print(", j)
last = src.index("        c.unregister_kv_cache", k)
src = src[:i] + '''
            import concurrent.futures
            import threading
            workers = 4
            start = threading.Barrier(workers, timeout=60)

            def request(w):
                begin = w * max(sizes) * 2
                stop = begin + size * 2
                destinations = [list(range(begin, stop))]
                actual = [layer[:, begin:stop] for layer in buffers]
                rows = []
                for j in range(repeat + 8):
                    k = key(f"read-{size}-{w}-{j}")
                    for tensor in actual:
                        tensor.zero_()
                    if j == 8:
                        start.wait()
                    t0 = time.perf_counter_ns()
                    c.lookup(k.no_worker_id_version(), 1).result(20)
                    assert c.wait_prefetch_status(k.request_id, 5.).result(20) == size*8
                    t1 = time.perf_counter_ns()
                    assert c.retrieve(k, 1, destinations, event, 0).result(20)[1]
                    c.end_session(k.request_id).result(20)
                    end = time.perf_counter_ns()
                    assert all(torch.equal(a,b) for a,b in zip(actual,expected,strict=True))
                    if j >= 8:
                        rows.append([t0,t1,end])
                return rows

            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as threads:
                all_rows = list(threads.map(request, range(workers)))
''' + src[j:k] + '''
            print(json.dumps(dict(size=size,backend=backend,samples=all_rows)),flush=True)
''' + src[last:]
exec(compile(src, "parallel-shm.py", "exec"))
