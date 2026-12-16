# CPU validation

Use the separate test plugin directory in [replay.sh](replay.sh). The y-step8 gRPC tests trigger MP module discovery including Pydantic imports. The timing environment alone cannot collect that full path. Keep the plugin off the timed PYTHONPATH.

The CPU stub skips three controller and storage test modules. Preserve those skips in the stock counts. For supplemental runs, [extra.py](extra.py) enables collection only at import and restores the stub before execution. Two test pools in the same process need distinct shared-memory names to avoid a second unlink of the same PID-based name at teardown.

For the real CLI probe, install [the server dependencies](03-server/server.txt) in a separate target directory. The CPU microbenchmark environment alone lacks the HTTP Server dependencies. Use `--supported-transfer-mode engine_driven` for inline gRPC. Check the selected pool under `/status` before timing. A CLI process that shuts down after the driver's SIGINT may return 130.
