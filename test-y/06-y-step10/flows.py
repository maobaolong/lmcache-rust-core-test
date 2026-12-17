"""Differential checks outside of the timed path. Reuse the CLI and seeding code."""
from pathlib import Path

code = Path("rpc.py").read_text()
code = code.replace('        "--disable-metrics",','        "--kv-event-log-size", "0", "--disable-metrics",')
i = code.index("            rows = []")
j = code.index("        c.unregister_kv_cache_engine_driven_context",i)
code = code[:i]+'''
            from dataclasses import replace
            from lmcache.v1.common.token_hasher import TokenHasher
            def held():
                with urllib.request.urlopen(f"http://127.0.0.1:{http}/status", timeout=10) as f:
                    state=json.load(f)
                return state["storage_manager"]["l1_managers"]["test"]["read_locked_count"],state["active_sessions"],state["active_prefetch_jobs"]
            def begin(k, count):
                c.lookup(k.no_worker_id_version(),1).result(10)
                hit=c.wait_prefetch_status(k.request_id,5.0).result(10)
                assert hit==8*count,(k,hit)
            def read(k,lo,hi,offset=0):
                result=c.prepare_retrieve(k,1,lo,hi-lo).result(10)
                assert result.success
                actual=decode_tensors(result.data,expected_shape=tensors[0].shape,expected_dtype=tensors[0].dtype,expected_count=hi-lo)
                assert all(torch.equal(x,y) for x,y in zip(actual,tensors[offset+lo:offset+hi],strict=True))
            def end(k):
                c.end_session(k.request_id).result(10)
                assert held()==(0,0,0),(k.request_id,held())
                print(json.dumps({"case":k.request_id,"remaining":held()}),flush=True)
            for packed in (False,True):
                def make(name):
                    k=key(name+("-packed" if packed else "-tokens"))
                    if packed:
                        h=TokenHasher(8).compute_packed_chunk_hashes(k.token_bytes)
                        return replace(k,token_bytes=b"",chunk_hashes=b"".join(h))
                    return k
                k=make("pages")
                begin(k,size)
                read(k,0,1)
                assert held()[0]==size-1
                read(k,1,size)
                assert c.commit_retrieve(k,1).result(10)
                end(k)
                k=make("early")
                begin(k,size)
                read(k,0,2)
                assert not c.commit_retrieve(k,1).result(10)
                end(k)
                k=replace(make("covered"),start=8)
                begin(k,size)
                assert held()[0]==size-1
                read(k,0,size-1,1)
                assert c.commit_retrieve(k,1).result(10)
                end(k)
                k=make("free")
                begin(k,size)
                c.free_lookup_locks(k.no_worker_id_version(),1,()).result(10)
                end(k)
                k=replace(make("salt"),cache_salt="other")
                begin(k,0)
                end(k)
            k=IPCCacheServerKey.from_token_ids("m",1,0,[size]*(8*size)+[999]*8,end=8*(size+1),request_id="partial")
            begin(k,size)
            shorter=replace(k,end=8*size)
            read(shorter,0,size)
            assert c.commit_retrieve(shorter,1).result(10)
            end(k)
            k=replace(k,request_id="past-hits")
            begin(k,size)
            try:
                page=c.prepare_retrieve(k,1).result(10)
                print(json.dumps({"case":"past-hits-response","success":page.success,"locks":held()[0]}))
            except Exception as e:
                print(json.dumps({"case":"past-hits-error","error":str(e),"locks":held()[0]}))
            c.end_session(k.request_id).result(10)
''' + code[j:]
exec(compile(code,'rpc.py','exec'))
