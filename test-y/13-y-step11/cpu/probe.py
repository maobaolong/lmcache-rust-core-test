import ctypes, time, gc, json
import importlib.util, os, pathlib, tempfile

so = next(
    pathlib.Path(os.environ["PYTHONPATH"]).glob("lmcache/v1/distributed/_rust_core*.so")
)
with tempfile.TemporaryDirectory() as temp:
    diagnostic = pathlib.Path(temp) / so.name
    diagnostic.write_bytes(
        so.read_bytes()
        .replace(b"PyEval_SaveThread", b"YyEval_SaveThread")
        .replace(b"PyEval_RestoreThread", b"YyEval_RestoreThread")
    )
    spec = importlib.util.spec_from_file_location("_rust_core", diagnostic)
    r = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r)
lib = ctypes.PyDLL(None)
lib.detached.restype = lib.count.restype = ctypes.c_uint64
gc.disable()
for n in (16, 256, 512, 4096):
    hashes = [i.to_bytes(32, "little") for i in range(n)]
    batch, other = [r.ObjectKeyBatch(hashes, [0], "model") for _ in range(2)]
    pos = list(range(n))
    l1 = r.RustDramL1(n * 4096)
    session = r.NativeSession(256, bytes(32))
    data = bytes(256 * 4 * n)
    seeded = r.RustDramL1(n * 4096, external=True, eviction="rust")
    handles = [
        h for _, h in seeded.reserve_write(batch, 4, [False] * n, layout=object())
    ]
    assert all(handles)
    seeded.finish_write(batch, handles)
    assert all(h is not None for _, h in seeded.reserve_read(batch))
    for name, f in [
        ("noop", lambda: None),
        ("select", lambda: batch.select(pos)),
        ("matches", lambda: batch.matches(other)),
        ("has_duplicates", batch.has_duplicates),
        ("is_evictable", lambda: l1.is_evictable(batch)),
        ("unsafe_read", lambda: seeded.unsafe_read(batch)),
        ("touch_policy", lambda: seeded.touch_policy_keys(batch)),
        ("memory_usage", l1.memory_usage),
        ("staging_bytes", l1.staging_bytes),
        ("lookup_prefix", lambda: l1.lookup_prefix(batch, 0)),
        ("session_lookup", lambda: session.lookup(data, n * 256)),
    ]:
        f()
        loops = max(8, 12000 // n)
        rows = []
        for trial in range(9):
            d = lib.detached()
            calls = lib.count()
            start = time.perf_counter_ns()
            for i in range(loops):
                f()
            wall = time.perf_counter_ns() - start
            detached = lib.detached() - d
            rows.append(
                [
                    wall / loops,
                    detached / loops,
                    (wall - detached) / loops,
                    (lib.count() - calls) / loops,
                ]
            )
        if name in ("lookup_prefix", "session_lookup"):
            assert all(x[-1] == 1 for x in rows), rows
        print(json.dumps(dict(name=name, n=n, samples=rows)), flush=True)
