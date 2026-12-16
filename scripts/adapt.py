"""Change the constructor/imports before timing, keeping the measured loops intact."""

from difflib import unified_diff
from pathlib import Path

base = Path("driver")
output = []
for stage in (3, 4, 7):
    dst = Path(f"backend{stage}")
    for file in (
        "runner/production_keys.py",
        "production.py",
        "inline.py",
        "inline61.py",
        "fairness.py",
        "packed.py",
    ):
        target = dst / file
        target.parent.mkdir(parents=True, exist_ok=True)
        file_in = (
            "runner/standalone.py"
            if stage == 3 and file == "runner/production_keys.py"
            else file
        )
        original = (base / file_in).read_text()
        code = original
        if stage >= 4:
            code = code.replace(
                "from lmcache.v1.distributed.config import DRAML1ManagerConfig, EvictionConfig",
                "from lmcache.v1.distributed.rust_backend.config import DRAML1ManagerConfig\\nfrom lmcache.v1.distributed.config import EvictionConfig".replace(
                    "\\n", "\n"
                ),
            )
            code = code.replace(
                "from lmcache.v1.distributed.l1_manager import create_l1_manager",
                "from lmcache.v1.distributed.rust_backend.factory import create_l1_manager",
            )
            code = code.replace(
                "from lmcache.v1.distributed.config import get_arg_parser",
                "from lmcache.v1.distributed.rust_backend.config import get_arg_parser",
            )
            code = code.replace(
                "from lmcache.v1.distributed.storage_manager import StorageManager",
                "from lmcache.v1.distributed.rust_backend.storage_manager import StorageManager",
            )
        if stage == 7:
            code = code.replace(
                "from lmcache.v1.distributed.api import ipc_key_to_native_batch",
                "from lmcache.v1.distributed.rust_backend.api import ipc_key_to_native_batch",
            )
            code = code.replace(
                "from lmcache.v1.multiprocess.modules.server_transfer import InlineTransferStrategy",
                "from lmcache.v1.multiprocess.rust_backend.server_transfer import InlineTransferStrategy",
            )
        compile(code, str(target), "exec")
        target.write_text(code)
        output.extend(
            unified_diff(
                original.splitlines(True),
                code.splitlines(True),
                str(base / file_in),
                str(target),
            )
        )
    link = dst / "src"
    if not link.is_symlink():
        link.symlink_to("../src")
Path("import-changes.diff").write_text("".join(output))
