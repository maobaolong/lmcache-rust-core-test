"""Start and stop the y-step8 MP entry point on loopback, with a CPU-only build."""

import os
import socket
import subprocess
import sys
import grpc
import torch

assert torch.version.cuda is None and not torch.cuda.is_available()
with socket.socket() as sock:
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
args = [
    sys.executable,
    "-m",
    "lmcache.v1.multiprocess.rust_backend.server",
    "--host",
    "127.0.0.1",
    "--port",
    str(port),
    "--disable-metrics",
    "--disable-grpc-metrics",
    "--native-request-keys",
    "--storage-manager",
    "rust",
    "--storage-controllers",
    "rust",
    "--eviction-policy",
    "LRU",
    "--l1-manager",
    '{"type":"DRAM","tag":"host","size_gb":0.01,"implementation":"rust",'
    '"eviction_implementation":"rust","use_lazy":false}',
]
proc = subprocess.Popen(args, env={**os.environ, "LMCACHE_TRACK_USAGE": "false"})
try:
    with grpc.insecure_channel(f"127.0.0.1:{port}") as channel:
        grpc.channel_ready_future(channel).result(timeout=30)
        assert proc.poll() is None
finally:
    proc.terminate()
    try:
        status = proc.wait(timeout=30)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()
        raise
assert status == 0
print(
    "PASS y-step8 optional MP server accepted a gRPC channel and closed cleanly on SIGTERM"
)
