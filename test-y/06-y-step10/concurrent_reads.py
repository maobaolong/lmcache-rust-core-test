"""Supplemental four-thread test. Share a registered client and use distinct sessions."""

from pathlib import Path

src = Path("rpc.py").read_text()
i = src.index("            rows = []")
j = src.index("            with urllib.request.urlopen",i)
k = src.index("            print(",j)
l = src.index("        c.unregister_kv_cache",k)
src = src[:i]+'''
            import concurrent.futures
            import threading
            workers=4
            start=threading.Barrier(workers, timeout=60)
            def request(w):
                rows=[]
                for j in range(repeat+8):
                    k=key(f"read-{size}-{w}-{j}")
                    if j==8:start.wait()
                    t0=time.perf_counter_ns()
                    c.lookup(k.no_worker_id_version(),1).result(20)
                    assert c.wait_prefetch_status(k.request_id,5.).result(20)==size*8
                    t1=time.perf_counter_ns()
                    page=c.prepare_retrieve(k,1).result(20)
                    assert page.success
                    chunks=decode_tensors(page.data,expected_shape=tensors[0].shape,
                         expected_dtype=tensors[0].dtype,expected_count=size)
                    assert c.commit_retrieve(k,1).result(20)
                    c.end_session(k.request_id).result(20)
                    end=time.perf_counter_ns()
                    assert all(torch.equal(a,b) for a,b in zip(chunks,tensors,strict=True))
                    if j>=8:rows.append([t0,t1,end])
                return rows
            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as threads:
                all_rows=list(threads.map(request,range(workers)))
''' + src[j:k]+'''
            print(json.dumps(dict(size=size,backend=backend,samples=all_rows)),flush=True)
''' + src[l:]
exec(compile(src,"parallel-rpc.py","exec"))
