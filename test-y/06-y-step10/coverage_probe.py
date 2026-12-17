"""Diagnostic only, outside the timed runs."""
from collections import Counter
from pathlib import Path
import atexit
import functools
import json
import sys

def probe():
    from lmcache.v1.distributed.storage_manager import StorageManager
    from lmcache.v1.distributed.l1_manager.rust_dram import RustDramL1Manager
    from lmcache.v1.multiprocess.rust_backend.session import Session
    from lmcache.v1.multiprocess.modules.lookup import LookupModule,EventType
    from lmcache.v1.multiprocess.modules.server_transfer import InlineTransferStrategy
    from lmcache.v1.multiprocess.engine_context import MPCacheServerContext
    from lmcache.v1.common.token_hasher import TokenHasher
    from lmcache.cli.main import main
    counts=Counter()
    def dump():
        Path("coverage.json").write_text(json.dumps(counts,sort_keys=True,indent=2)+"\n")
    atexit.register(dump)
    def watch(cls,m):
        fn=getattr(cls,m,None)
        if not fn:return
        @functools.wraps(fn)
        def call(self,*args,**kwargs):
            if m=='lookup':
                ctx=self._ctx
                sm=ctx.storage_manager
                counts[f"{type(ctx).__name__}, flag={sm._native_request_keys}, legacy_owner={bool(sm.native_request_read_l1())}, lookup_events={ctx.event_bus.has_subscribers(EventType.MP_LOOKUP)}"]+=1
            result=fn(self,*args,**kwargs)
            counts[m]+=1
            return result
        setattr(cls,m,call)
    for cls,methods in [(LookupModule,["lookup"]),(Session,["lookup_tokens","inline_hashes"]),(RustDramL1Manager,["lookup_native_prefix","read_native_batch","finish_native_read","_finish_inline","touch_native_batch"]),(InlineTransferStrategy,["prepare_native"]),(MPCacheServerContext,["resolve_obj_keys"]),(TokenHasher,["compute_packed_chunk_hashes"])]:
        for m in methods:watch(cls,m)
    main()
if __name__=="__main__":
    if len(sys.argv)>1:
        probe()
    else:
        driver=Path("rpc.py").read_text()
        key='"-m",\n        "lmcache.cli.main",'
        assert driver.count(key)==1
        driver=driver.replace(key,'"coverage_probe.py",')
        sys.argv=["rpc.py","2","4,128,512","full"]
        exec(compile(driver, "rpc.py", "exec"))
