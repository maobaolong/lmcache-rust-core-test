"""CPU round trip using the production controllers and the in-memory test L2."""

import torch
from lmcache.v1.distributed.api import MemoryLayoutDesc, ObjectKey
from lmcache.v1.distributed.l2_adapters.mock_l2_adapter import MockL2AdapterConfig
from lmcache.v1.distributed.rust_backend.config import parse_args
from lmcache.v1.distributed.rust_backend.storage_manager import StorageManager
from lmcache.v1.distributed.storage_manager import l1_owners_of
from tests.v1.distributed.utils import single_row_spec, wait_until

assert torch.version.cuda is None and not torch.cuda.is_available()
layout = MemoryLayoutDesc([torch.Size([1024])], [torch.float32])
keys = [ObjectKey(ObjectKey.IntHash2Bytes(i), "test", 0) for i in range(8)]

for backend in ("python", "rust"):
    config = parse_args(
        [
            "--storage-manager",
            "rust",
            "--storage-controllers",
            backend,
            "--eviction-policy",
            "LRU",
            "--l1-manager",
            '{"type":"DRAM","tag":"host","size_gb":0.01,"implementation":"rust",'
            '"eviction_implementation":"rust","use_lazy":false}',
        ]
    )
    sm = StorageManager(config)
    try:
        (manager,) = sm.l1_managers()
        for value in (1, 2):
            idx = sm.add_l2_adapter(
                MockL2AdapterConfig(max_size_gb=0.01, mock_bandwidth_gb=10.0)
            )
            adapter = sm._l2_adapters[idx]
            reserved = sm.reserve_write(keys, layout)
            assert len(reserved) == len(keys)
            for i, key in enumerate(keys):
                reserved[key].tensor.fill_(value + i)
            sm.finish_write(keys, l1_owners_of(reserved))
            del reserved
            assert wait_until(
                lambda: all(
                    adapter.debug_has_key(k) and manager.is_key_evictable(k)
                    for k in keys
                )
            )
            assert sm.delete_l1_keys(keys) == (len(keys), 0)
            handle = sm.submit_prefetch_task(single_row_spec(keys, layout))
            completed = []

            def poll():
                result = sm.query_prefetch_status(handle)
                if result is not None:
                    completed.append(result)
                    return True
                return False

            assert wait_until(poll)
            (result,) = completed
            assert result.hit_cells[0].popcount() == len(keys)
            with sm.read_prefetched_results(keys, result.l1_owners) as records:
                assert len(records) == len(keys)
                for i, item in enumerate(records):
                    assert torch.all(item.tensor == value + i)
            sm.finish_read_prefetched(keys, l1_owners=result.l1_owners)
            assert wait_until(lambda: manager.get_prefetch_locked_bytes() == 0)
            sm.delete_l2_adapter(idx)
            assert idx not in sm._l2_adapters
            assert sm.delete_l1_keys(keys) == (len(keys), 0)
            assert sm.memcheck()
            print(
                f"PASS {backend} controllers, attach/store/evict/reload/release/detach cycle {value}"
            )
    finally:
        sm.close()
