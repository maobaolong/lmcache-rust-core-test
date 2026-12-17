"""Check the implementation of existing manager methods on the tested sources."""
import ast
from pathlib import Path

for path in ("distributed/l1_manager/rust_dram", "distributed/storage_manager"):
    def methods(lane):
        tree = ast.parse((Path(lane) / "lmcache/v1" / (path + ".py")).read_bytes())
        return {
            (cls.name, method.name, index): ast.dump(method)
            for cls in tree.body if isinstance(cls, ast.ClassDef)
            for name in {node.name for node in cls.body
                         if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
            for index, method in enumerate(
                item for item in cls.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                and item.name == name
            )
        }

    reference = methods("y9")
    assert reference
    for candidate in ("batch", "native"):
        current = methods(candidate)
        assert reference.items() <= current.items(), reference.keys() - current.keys()
        print(path, candidate, len(reference), "method definitions unchanged")
