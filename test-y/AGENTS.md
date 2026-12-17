# CPU validation

Use the separate test plugin directory in [replay.sh](replay.sh). The y-step8 gRPC tests trigger MP module discovery including Pydantic imports. The timing environment alone cannot collect that full path. Keep the plugin off the timed PYTHONPATH.

The CPU stub skips three controller and storage test modules. Preserve those skips in the stock counts. For supplemental runs, [extra.py](extra.py) enables collection only at import and restores the stub before execution. Two test pools in the same process need distinct shared-memory names to avoid a second unlink of the same PID-based name at teardown.

For the real CLI probe, install [the server dependencies](03-server/server.txt) in a separate target directory. The CPU microbenchmark environment alone lacks the HTTP Server dependencies. Use `--supported-transfer-mode engine_driven` for inline gRPC. Check the selected pool under `/status` before timing. A CLI process that shuts down after the driver's SIGINT may return 130.

For [server-driven CPU SHM runs](07-lmcache-driven/METHOD.md), skip candidate ports with an existing FD channel socket. A free TCP port alone does not prove its Unix socket path is free. After a retrieve, read-lock callbacks can finish after the RPC reply. Poll for idle state outside timing with a bounded timeout. Verify packed reads with the separate path probe and keep the token and client-hash settings distinct.

For the CPU Server timing breakdown, check the transport chosen in the Server log. This build selects the asyncio gRPC Server when pygrpc-native is absent. Instrumenting the synchronous dispatcher misses those calls. Use the same monotonic clock on the client and Server, close buffered trace files explicitly at exit and verify exactly one dispatch and one handler for every measured unary RPC. Keep those measurements separate from the uninstrumented timing run.

For the integrated y-step8 and y-step9 revisions the packed converter lives in lmcache.v1.distributed.rust_backend.api. Update the import only in the replay copy of driver/packed.py as in [the setup script](05-y-step9/setup.sh). Preserve the original input and timing loops for comparability.
