"""Attribute traced tensor-view time to recorded GC intervals without changing scores."""

from pathlib import Path
import json
import statistics

for v in ("x8", "y7w"):
    for row in Path(v + "-trace.jsonl").read_text().splitlines():
        data = json.loads(row)
        events = data["events"]
        paused = [
            (a, b, g)
            for (a, p, g), (b, q, g2) in zip(events, events[1:])
            if p == "start" and q == "stop" and g == g2
        ]
        samples = data["samples"]
        assert len(samples) == 300
        times = [(r[4] - r[3]) * 1000 for r in samples]
        costs = [
            sum((b - a) * 1000 for a, b, _ in paused if r[3] <= a <= b <= r[4])
            for r in samples
        ]
        long = [i for i, t in enumerate(times) if t > 2.0]
        print(
            v,
            data["mode"],
            "mean_ms",
            round(statistics.mean(times), 4),
            "mean_gc_ms",
            round(statistics.mean(costs), 4),
            "over_2ms",
            len(long),
            "including_gc_over_0.5ms",
            sum(costs[i] > 0.5 for i in long),
        )
