"""Compare exposed native signatures and exercise shared batches and controllers."""

from concurrent.futures import ThreadPoolExecutor
import json
from lmcache.v1.distributed import _rust_core as r

objects = [
    r.ObjectKeyBatch,
    r.RustDramL1,
    r.ControllerPoller,
    r.PrefetchQueue,
    r.StoreBudget,
]
api = {
    f"{cls.__name__}.{k}": str(getattr(fn, "__text_signature__", None))
    for cls in objects
    for k, fn in vars(cls).items()
    if callable(fn)
}
print(json.dumps(api, sort_keys=True))
queue = r.PrefetchQueue()
budget = r.StoreBudget()
for n in (127, 128, 511, 512, 513, 2048):
    hashes = [i.to_bytes(32, "little") for i in range(n)]
    batch = r.ObjectKeyBatch.from_packed(
        b"".join(hashes), 32, 0, n, [0], "m", 0, "", {}
    )
    other = r.ObjectKeyBatch(hashes, [0], "m")
    l1 = r.RustDramL1(n * 4096, external=True, eviction="rust")
    handles = [h for _, h in l1.reserve_write(batch, 4, [False] * n, layout=object())]
    assert all(handles)
    l1.finish_write(batch, handles)
    handles = [h for _, h in l1.reserve_read(batch)]

    def check(w):
        for i in range(24):
            assert other.matches(batch) and not batch.has_duplicates()
            assert batch[::-1].select(list(reversed(range(n)))).matches(other)
            assert batch.select([0] * n).has_duplicates()
            assert not l1.is_evictable(batch)
            assert all(h is not None for _, h in l1.unsafe_read(batch))
            l1.touch_policy_keys(batch)
            assert l1.memory_usage() == (4096 * n, 4096 * n)
            assert l1.staging_bytes() == 0
            task = (w, i)
            budget.record(task, 2**50, batch, [4] * n)
            assert budget.bytes() == 4 * n
            budget.finish(task)
            queue.submit(queue.next_id(), task, False)
            queue.drain_submissions()
            queue.peek()

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(check, range(4)))
    assert budget.bytes() == 0
    budget.clear()
    assert len({queue.pop()[0] for _ in range(4 * 24)}) == 4 * 24
    assert queue.pop() is None
    queue.clear()
    assert all(h is not None for h in handles)
    l1.finish_read_by_key(batch, 1)
    assert l1.is_evictable(batch)
    print(n, "ok")
