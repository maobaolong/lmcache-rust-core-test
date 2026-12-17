"""Run the stock LMCache Server benchmark and save its unrounded samples."""
import dataclasses
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.request

from lmcache.cli.main import main
from lmcache.cli.commands.bench.server_bench import command
from lmcache.v1.multiprocess.object_group_transfer import direct_copy

variant, round_id, size = sys.argv[1:]
assert variant in ("pr", "dev")
assert hasattr(direct_copy, "_coalesce_nhd_blocks") == (variant == "pr")
root = Path("/bench/pr" if variant == "pr" else "/bench/src")
assert Path(direct_copy.__file__).is_relative_to(root)
assert sorted(os.sched_getaffinity(0)) == list(range(100, 108))
scenarios = [(256, "sequential"), (1024, "sequential"),
             (4096, "sequential"), (4096, "random")]
if int(round_id) % 2 == 0:
    scenarios.reverse()
n = int(size)
emit = command._emit_server_bench_metrics


def save(command, args, result):
    # This runs after the CLI stops its timer and closes all clients.
    rec = dict(variant=variant, round=int(round_id), tokens=args.num_tokens,
               allocation=args.block_allocation, **dataclasses.asdict(result))
    with open("samples.jsonl", "a") as f:
        print(json.dumps(rec), file=f)
    print("FINISHED", variant, round_id, args.num_tokens, args.block_allocation,
          result.completed_runs, result.elapsed_seconds, flush=True)
    assert result.completed_runs == n and not result.interrupted
    assert all(all(v) and len(v) == n for v in result.checks.values()), result.checks
    assert result.passed_count("checksum_match") == n
    assert set(result.latencies_ms) == {"cold.lookup", "cold.store",
                                        "warm.lookup", "warm.retrieve"}
    assert all(len(v) == n for v in result.latencies_ms.values())
    emit(command, args, result)
    if n > 1:
        from hits import sample_hits
        sample_hits(args, variant, round_id)


command._emit_server_bench_metrics = save
server = [sys.executable, "-m", "lmcache.cli.main", "server",
          "--host", "127.0.0.1", "--http-host", "127.0.0.1", "--port", "5555",
          "--http-port", "8080", "--grpc-server-mode", "aio",
          "--supported-transfer-mode", "lmcache_driven", "--chunk-size", "256",
          "--eviction-policy", "LRU", "--l1-manager",
          json.dumps(dict(type="DRAM", tag="test", size_gb=6.0, use_lazy=False)),
          "--disable-metrics", "--disable-grpc-metrics"]
if n == 1 and variant == "pr":
    server[1:3] = ["/bench/probe.py"]
with open(f"{variant}-{round_id}.log", "w") as log:
    p = subprocess.Popen(server, stdout=log, stderr=subprocess.STDOUT)
try:
    for _ in range(180):
        if p.poll() is not None:
            raise RuntimeError("server exited")
        try:
            with urllib.request.urlopen("http://127.0.0.1:8080/status", timeout=2) as f:
                status = json.load(f)
            if status["is_healthy"] and status["chunk_size"] == 256:
                with socket.create_connection(("127.0.0.1", 5555), timeout=1):
                    break
        except OSError:
            pass
        time.sleep(0.5)
    else:
        raise TimeoutError("server startup failed")
    for i, (tokens, order) in enumerate(scenarios):
        start = (i + 1) * 10000
        main(["bench", "server", "--rpc-url", "grpc://127.0.0.1:5555",
              "--transfer-mode", "lmcache_driven", "--mode", "gpu", "--url", "",
              "--kvcache-shape-spec", "(2,1024,16,8,128):bfloat16:36",
              "--start", str(start), "--end", str(start + n), "--interval", "0",
              "--num-tokens", str(tokens), "--block-allocation", order])
finally:
    if p.poll() is None:
        p.terminate()
        try:
            p.wait(timeout=45)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            raise
    for port in (5555, 8080):
        with socket.socket() as sock:
            assert sock.connect_ex(("127.0.0.1", port)) != 0
