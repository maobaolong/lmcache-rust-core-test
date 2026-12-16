"""Independent coverage probe. Never imported during a scored run."""
from collections import Counter
from pathlib import Path
import atexit
import json
import sys


def probe():
    from lmcache.v1.distributed.l1_manager.rust_dram import _PinnedPool
    from lmcache.v1.multiprocess.session import Session
    from lmcache.cli.main import main
    counts=Counter()

    def dump():
        Path("coverage.json").write_text(json.dumps(counts,sort_keys=True,indent=2)+"\n")

    atexit.register(dump)
    batch=_PinnedPool._inline_batch
    compute=Session._compute_hash

    def checked_batch(pool,first,offsets):
        result=batch(pool,first,offsets)
        counts[f"batch-{len(offsets)}-{result is not None}"]+=1
        return result

    def checked_compute(self,end):
        if self._lookup_hashes and not self.num_chunks_processed:
            counts[f"prefix-{len(self._lookup_hashes)}"]+=1
        return compute(self,end)

    _PinnedPool._inline_batch=checked_batch
    Session._compute_hash=checked_compute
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
