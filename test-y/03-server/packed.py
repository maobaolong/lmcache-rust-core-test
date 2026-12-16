import subprocess, sys, json, urllib.request, time, signal, os
from rpc import port, GrpcMultiprocessClient

grpc, http = port(), port()
cmd = [
    sys.executable,
    "-m",
    "lmcache.cli.main",
    "server",
    "--host",
    "127.0.0.1",
    "--http-host",
    "127.0.0.1",
    "--http-port",
    str(http),
    "--port",
    str(grpc),
    "--eviction-policy",
    "LRU",
    "--l1-manager",
    '{"type":"DRAM","tag":"test","size_gb":0.02,"implementation":"rust","eviction_implementation":"rust"}',
    "--storage-manager",
    "rust",
    "--storage-controllers",
    "rust",
    "--native-request-keys",
    "--disable-metrics",
    "--disable-grpc-metrics",
]
with open("packed.log", "w") as log:
    p = subprocess.Popen(
        cmd,
        stdout=log,
        stderr=subprocess.STDOUT,
        env={**os.environ, "LMCACHE_TRACK_USAGE": "false"},
    )
c = GrpcMultiprocessClient(f"grpc://127.0.0.1:{grpc}")
try:
    for _ in range(100):
        assert p.poll() is None
        try:
            with urllib.request.urlopen(
                f"http://127.0.0.1:{http}/status", timeout=2
            ) as r:
                x = json.load(r)
            if c.ping(1).result(2):
                break
        except OSError:
            time.sleep(0.25)
    else:
        raise RuntimeError("timeout")
    sm = x["storage_manager"]
    assert x["is_healthy"]
    assert (
        sm["l1_managers"]["test"]["implementation"]
        == sm["implementation"]
        == sm["store_controller"]["implementation"]
        == sm["prefetch_controller"]["implementation"]
        == "rust"
    )
    print("PASS standard CLI packed mode startup, gRPC ping and component status")
finally:
    c.close()
    if p.poll() == None:
        p.send_signal(signal.SIGINT)
    p.wait(25)
