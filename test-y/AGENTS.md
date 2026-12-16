# CPU validation

Use the separate test plugin directory in [replay.sh](replay.sh). The y-step8 gRPC tests trigger MP module discovery including Pydantic imports. The timing environment alone cannot collect that full path. Keep the plugin off the timed PYTHONPATH.

The CPU stub skips three controller and storage test modules. Preserve those skips in the stock counts. For supplemental runs, [extra.py](extra.py) enables collection only at import and restores the stub before execution. Two test pools in the same process need distinct shared-memory names to avoid a second unlink of the same PID-based name at teardown.
