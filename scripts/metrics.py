"""Validate hashes, protocol, key counts, metrics and units before aggregation."""

import hashlib
import json
import math
from pathlib import Path
from statistics import geometric_mean

schema = json.loads(Path(__file__).with_name("schema.json").read_text())
sections = list(schema) + ["packed"]


def _metrics(result: dict) -> dict[str, float]:
    values = {
        "fill (s)": result["fill"]["seconds"],
        "fill (keys/s)": result["fill"]["keys_per_s"],
        "peak RSS after fill (MiB)": result["rss_mb_after_fill"],
        "GC tracked objects": result["gc"]["tracked_objects"],
        "GC median (ms)": result["gc"]["collect_ms_median"],
    }
    for i, value in enumerate(result["gc"]["collect_ms_all"], 1):
        values[f"GC {i} (ms)"] = value
    for method in (
        "reserve_write",
        "finish_write",
        "reserve_read",
        "unsafe_read",
        "finish_read",
        "touch",
        "evict",
    ):
        for stat, value in result["latency"][method].items():
            values[f"{method} {stat}"] = value
    expected = {
        (op, keys, count)
        for op in ("read", "write")
        for keys in ("disjoint", "overlapping")
        for count in result["params"]["threads"]
    }
    for point in result["scaling"]:
        point_id = (point["workload"], point["key_set"], point["threads"])
        if point_id not in expected:
            raise SystemExit(f"Duplicate or unexpected scaling point {point_id}")
        expected.remove(point_id)
        label = "{workload} {key_set} {threads}T".format(**point)
        for key in ("seconds", "keys_per_s", "calls_per_s", "gc_seconds"):
            if key in point:
                values[f"{label} {key}"] = point[key]
        if point["workload"] == "write" and "committed_keys" in point:
            for field in ("attempted_keys", "committed_keys"):
                values[f"{label} {field}"] = point[field]
            values[f"{label} committed/s"] = point["committed_keys"] / point["seconds"]
    if expected:
        raise SystemExit(f"Missing scaling points in {result['impl']}: {expected}")
    return values


params = dict(
    objects=1000000,
    batch=1000,
    calls=300,
    hash_len=32,
    threads=[1, 2, 4, 8, 16],
    scaling_seconds=2.0,
    seed=0,
)


def pct(a, b, d):
    if a is None or not b or d == "·":
        return None
    return 100 * (a - b) / b * (1 if d == "↑" else -1)


def validate(path, impl):
    r = json.loads(path.read_bytes())
    assert r["params"] == params and r["impl"] == impl, (path, r["impl"], impl)
    assert r["env"]["python"] == "3.12.16" and r["env"]["gil_enabled"]
    assert math.isclose(r["fill"]["seconds"] * r["fill"]["keys_per_s"], 1000000)
    assert (
        len(r["gc"]["collect_ms_all"]) == 3
        and len(r["latency"]) == 7
        and len(r["scaling"]) == 20
    )
    metrics = _metrics(r)
    assert len(metrics) == 146, (path, len(metrics))
    for pt in r["scaling"]:
        s = pt["seconds"]
        assert s >= 1.99 and pt["keys_per_s"] > 0 and pt["calls_per_s"] > 0, (path, pt)
        if pt["workload"] == "read":
            assert math.isclose(pt["keys_per_s"], 1000 * pt["calls_per_s"]), (path, pt)
        assert 0 <= pt["gc_seconds"] <= s
        t, c = pt["attempted_keys"], pt["committed_keys"]
        if pt["workload"] == "write":
            assert t >= c > 0 and t % 1000 == 0
            assert pt["key_set"] != "disjoint" or t == c
            assert math.isclose(pt["keys_per_s"] * s, 2 * t + c)
            lab = "{workload} {key_set} {threads}T".format(**pt)
            metrics[lab + " attempted/s"] = t / s
            metrics[lab + " success_pct"] = 100 * c / t
        else:
            assert t == c == 0
    assert len(metrics) == 166
    assert all(math.isfinite(v) and v >= 0 for v in metrics.values())
    return metrics


schema["packed"] = {
    f"{keyset} {part} {stat}_ms": ("ms", "↓")
    for keyset in ["random", "overlapping"]
    for part in ("decode", "reserve", "read", "views", "finish", "cycle")
    for stat in ("median", "p90", "mean", "p99")
}


def parse(path, lane, g):
    sha = {
        f: s
        for s, f in (
            r.split() for r in (path.parent / "SHA256SUMS").read_text().splitlines()
        )
    }
    assert sha[path.name] == hashlib.sha256(path.read_bytes()).hexdigest()
    if g == "public":
        v = validate(path, "python_keys" if lane == "python" else "integrated_keys")
        v["GC total (s)"] = sum(x for k, x in v.items() if k.endswith("gc_seconds"))
    else:
        a = json.loads(path.read_bytes())
        if g == "workers":
            v = {}
            for r in a:
                nt = r.pop("workers")
                c = r.pop("calls")
                assert len(c) == nt and sum(c) > 0 and min(c) >= 0
                v.update(
                    {
                        f"{nt}T " + k: x
                        for k, x in dict(
                            **r,
                            min_cycles=min(c),
                            max_cycles=max(c),
                            total_cycles=sum(c),
                        ).items()
                    }
                )
        else:
            v = {k + " " + sub: x for k, b in a.items() for sub, x in b.items()}
    expected = {
        k
        for k in schema[g]
        if not (g == "production" and lane in ("python", "x5", "x4") and "ordered" in k)
    }
    assert set(v) == expected, (path, set(v) ^ expected)
    assert all(math.isfinite(x) and x >= 0 for x in v.values())
    return v


def gm(v, pre, end):
    return geometric_mean(
        x for k, x in v.items() if k.startswith(pre) and k.endswith(end)
    )


rates = {
    "Read + write": ("", " keys_per_s"),
    "Read": ("read ", " keys_per_s"),
    "Disjoint read": ("read disjoint ", " keys_per_s"),
    "Overlapping read": ("read overlapping ", " keys_per_s"),
    "Write": ("write ", " keys_per_s"),
    "Disjoint write": ("write disjoint ", " keys_per_s"),
    "Overlapping write": ("write overlapping ", " keys_per_s"),
    "Successful writes": ("write ", " committed/s"),
    "Disjoint commits": ("write disjoint ", " committed/s"),
    "Overlapping commits": ("write overlapping ", " committed/s"),
    "Batch latency": ("", "_ms"),
}


def agg(v):
    return {
        k: gm(v, *x) / (1 if k == "Batch latency" else 1e6) for k, x in rates.items()
    }


def iscore(k):
    return k.endswith(("_ms", " keys_per_s", " committed/s"))


def compare(a, b, g, core=False):
    return {
        k: pct(x, b.get(k), schema[g][k][1])
        for k, x in a.items()
        if not core or iscore(k)
    }


def delta(a, b, g, core=False):
    v = {k: p for k, p in compare(a, b, g, core).items() if p is not None}
    under = [k for k, p in v.items() if p < -10]
    vals = [(x, k) for k, x in v.items()]
    return (
        len(v),
        sum(p > 0 for p in v.values()),
        sum(p < 0 for p in v.values()),
        len(under),
        sum(abs(p) <= 10 for p in v.values()),
        [(k, round(x, 2)) for x, k in sorted(vals)[:3]],
    )


def factor(a, b, d):
    if d not in ["↑", "↓"]:
        return ""
    if not a or not b:
        return "—"
    if a == b:
        return "⚪ 1.00×"
    ratio = max(a, b) / min(a, b)
    digits = 2
    while round(ratio, digits) == 1 and digits < 10:
        digits += 1
    return ("🟢 " if (a > b) == (d == "↑") else "🔴 ") + f"{ratio:.{digits}f}×"
