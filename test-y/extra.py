"""Supplement the stock run with host-only tests behind a device import guard."""

from dataclasses import replace
from itertools import count
import os
from importlib import import_module
from pathlib import Path
from unittest.mock import patch
import pytest
import torch
from lmcache import torch_dev, torch_device_type

assert torch_device_type == "cpu" and torch.version.cuda is None
assert not torch_dev.is_available()
files = [
    "tests/v1/distributed/storage_controllers/test_store_controller.py",
    "tests/v1/distributed/storage_controllers/test_prefetch_controller.py",
    "tests/v1/distributed/test_distributed_storage_manager.py",
]
# Only enter the three modules at import time. Restore the CPU stub before
# pytest runs any fixtures or tests. No device operations are substituted.
with patch.object(torch_dev, "is_available", return_value=True):
    for name in files:
        import_module(".".join(Path(name).with_suffix("").parts))
assert not torch_dev.is_available()
# Some tests create two L1 pools in one process. The PID-only default
# aliases their shared memory and causes a second unlink during teardown.
prefetch = import_module(
    "tests.v1.distributed.storage_controllers.test_prefetch_controller"
)
original = prefetch.make_l1_config
ids = count()


def isolated_config(*args, **kwargs):
    config = original(*args, **kwargs)
    memory = config.memory_config
    if not memory.shm_name:
        return config
    unique = f"{memory.shm_name}_{next(ids)}"
    return replace(config, memory_config=replace(memory, shm_name=unique))


if not os.getenv("USE_DEFAULT_NAMES"):
    prefetch.make_l1_config = isolated_config

raise SystemExit(
    pytest.main(
        [
            "-p",
            "anyio.pytest_plugin",
            "-p",
            "pytest_asyncio.plugin",
            "--assert=plain",
            "-q",
            "-rsf",
            *files,
        ]
    )
)
