# CPU validation

Use the separate test plugin directory in [replay.sh](replay.sh). The y-step8 gRPC tests trigger MP module discovery including Pydantic imports. The timing environment alone cannot collect that full path. Keep the plugin off the timed PYTHONPATH.

The CPU stub skips three controller and storage test modules. Preserve those skips in the stock counts. For supplemental runs, [extra.py](extra.py) enables collection only at import and restores the stub before execution. Two test pools in the same process need distinct shared-memory names to avoid a second unlink of the same PID-based name at teardown.

For the real CLI probe, install [the server dependencies](03-server/server.txt) in a separate target directory. The CPU microbenchmark environment alone lacks the HTTP Server dependencies. Use `--supported-transfer-mode engine_driven` for inline gRPC. Check the selected pool under `/status` before timing. A CLI process that shuts down after the driver's SIGINT may return 130.

For [server-driven CPU SHM runs](07-lmcache-driven/METHOD.md), skip candidate ports with an existing FD channel socket. A free TCP port alone does not prove its Unix socket path is free. After a retrieve, read-lock callbacks can finish after the RPC reply. Poll for idle state outside timing with a bounded timeout. Verify packed reads with the separate path probe and keep the token and client-hash settings distinct.

For the CPU Server timing breakdown, check the transport chosen in the Server log. This build selects the asyncio gRPC Server when pygrpc-native is absent. Instrumenting the synchronous dispatcher misses those calls. Use the same monotonic clock on the client and Server, close buffered trace files explicitly at exit and verify exactly one dispatch and one handler for every measured unary RPC. Keep those measurements separate from the uninstrumented timing run.

For the integrated y-step8 and y-step9 revisions the packed converter lives in lmcache.v1.distributed.rust_backend.api. Update the import only in the replay copy of driver/packed.py as in [the setup script](05-y-step9/setup.sh). Preserve the original input and timing loops for comparability.

For engine-driven native reads, verify path counts with [the CLI probe](06-y-step10/coverage_probe.py). Disabling metrics leaves logging subscribers active, so a Rust pool alone does not prove that a read used native batches. Keep logging and event defaults in timed runs. The separate [lifecycle probe](06-y-step10/flows.py) disables the KV event log to test both token and client-hashed requests.

For the [LMCache-driven CPU SHM driver](06-y-step10/lm_driven.py), drain the device callbacks through the status endpoint after seeding and after each size. A successful store can still have outstanding write locks and a successful retrieve can still hold read locks. Keep those bounded checks outside the latency interval. Clear destinations before reading to detect a missing copy.

For the [CUDA transfer comparison](09-gpu-transfer/METHOD.md), both workers must place the same KV data in paged device buffers. Inline decode alone omits scatter, temporary pinning and synchronization. For CUDA IPC, wait on the imported Server completion event before the client device fence. Clear destination pages and verify the full payload outside timing. The pinned image includes pygrpc-native, so select aio explicitly to match the earlier RPC transport. Use the Python interpreter in the image virtual environment for dependency checks.

For the [native Token replay](10-native-token/METHOD.md), mount the checksum-verified Qwen configuration as `/bench/model.json` before starting even a smoke run. A Git archive excludes generated gRPC stubs. Generate them in each source tree with that tree first on PYTHONPATH and the pinned grpcio-tools package. Share the CUDA extension only across identical CUDA sources. Keep the Rust extension paired with its own source revision.

For [Python NHD server runs](12-dev-nhd/README.md), `lmcache bench server` counts one cold/warm pair per completed sequence. Its loop timer includes deterministic KV generation and client checksums even with an empty HTTP checksum URL. Keep those timings separate from repeated cache hits. Use the keyword-only `token_ids=` argument when calling `ServerBenchClient.create_request`, and check both sequential and random dispatch in an untimed run.

For [y-step11](13-y-step11/), verify PyEval_SaveThread interception with a known detached operation before interpreting zero counts. The pinned standalone Python exports the CPython symbols itself. Preloading a wrapper alone silently gave zero detach calls. Use the isolated diagnostic copy in [probe.py](13-y-step11/cpu/probe.py) and never use that copy for performance runs. For external RustDramL1 buffers, release aggregate read locks with finish_read_by_key. Their DramLease objects are not the MemoryHandle inputs of finish_read.

For BF16 round-trip tests, choose exactly representable payload markers. Integers 1–129 work for the 128 single-writer repetitions plus warmup. A stride of eight plus one eventually reaches 257 and rounds in BF16, creating a false mismatch. Keep the per-wave prefixes unique and check the complete payload. Isolate route probes from scored GPU jobs even when they use the same reserved container.
