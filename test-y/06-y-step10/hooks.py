"""Diagnostic-only spans. Both processes share Linux CLOCK_MONOTONIC."""

import functools
import gc
import os
import time

now = time.perf_counter_ns
sink = None


def start_trace(path):
    global sink
    sink = open(path, "w", buffering=65536)
    import atexit

    atexit.register(sink.close)

    def gc_event(phase, info):
        if phase == "start":
            gc_event.ts = now()
        elif getattr(gc_event, "ts", None):
            span("gc" + str(info["generation"]), gc_event.ts, now())
            gc_event.ts = None

    gc.callbacks.append(gc_event)


def span(label, start, stop):
    if sink and not sink.closed:
        sink.write(f"{start} {stop} {label}\n")


def timed(original, label):
    @functools.wraps(original)
    def measure(*a, **kw):
        t = now()
        try:
            return original(*a, **kw)
        finally:
            span(label, t, now())

    return measure


def wrap(target, method, label):
    setattr(target, method, timed(getattr(target, method), label))


def context(target, method, label):
    original = getattr(target, method)

    class TimedContext:
        def __init__(self, cm):
            self.cm = cm

        def __enter__(self):
            t = now()
            try:
                return self.cm.__enter__()
            finally:
                span(label, t, now())

        def __exit__(self, *args):
            t = now()
            try:
                return self.cm.__exit__(*args)
            finally:
                span(label, t, now())

    @functools.wraps(original)
    def measure(*a, **kw):
        return TimedContext(original(*a, **kw))

    setattr(target, method, measure)


def server():
    from lmcache.v1.multiprocess.modules import lookup as l, server_transfer as s
    from lmcache.v1.multiprocess.modules.engine_driven_transfer import (
        EngineDrivenTransferModule as E,
    )
    from lmcache.v1.multiprocess.transport.grpc_impl.aio_server import (
        GrpcAioMultiprocessServer as Server,
    )
    from lmcache.v1.multiprocess.engine_context import MPCacheServerContext
    from lmcache.v1.multiprocess.session import Session
    from lmcache.v1.distributed.storage_manager import StorageManager as SM
    from lmcache.v1.distributed.l1_manager.dram import DramL1Manager
    from lmcache.v1.distributed.l1_manager.rust_dram import RustDramL1Manager
    from lmcache.v1.transport import tensor_wire as wire
    from lmcache.cli.main import main

    start_trace(os.environ["SERVER_SPANS"])
    dispatch = Server.dispatch

    @functools.wraps(dispatch)
    async def timed_dispatch(*a, **kw):
        t = now()
        try:
            return await dispatch(*a, **kw)
        finally:
            span("dispatch", t, now())

    Server.dispatch = timed_dispatch
    for method in ("lookup", "wait_prefetch_status", "end_session"):
        wrap(l.LookupModule, method, "handler." + method)
    for method in ("prepare_retrieve", "commit_retrieve"):
        wrap(E, method, "handler." + method)
    wrap(l, "_key_chunk_hashes", "hash")
    wrap(l, "ipc_key_to_grouped_object_keys", "lookup_keys")
    wrap(Session, "update_from_key", "session_update")
    wrap(MPCacheServerContext, "resolve_obj_keys", "resolve_keys")
    wrap(SM, "submit_prefetch_task", "prefetch")
    wrap(l.LookupModule, "_consume_prefetch_result", "prefetch_result")
    context(s.InlineTransferStrategy, "_read_groups", "views")
    context(SM, "read_prefetched_results", "storage_read")
    wrap(SM, "finish_read_prefetched", "storage_finish")
    for cls in (DramL1Manager, RustDramL1Manager):
        for name, label in [
            ("reserve_prefetch_hits", "reserve"),
            ("reserve_read", "reserve"),
            ("read_locked_views", "read"),
            ("unsafe_read", "read"),
            ("finish_read", "finish"),
        ]:
            if hasattr(cls, name):
                wrap(cls, name, "l1_" + label)
    from lmcache.v1.multiprocess.rust_backend.session import Session as Packed
    from lmcache.v1.multiprocess.rust_backend import engine_context
    if hasattr(engine_context, "InlineContext"):
        wrap(engine_context.InlineContext, "inline_capture", "resolve_keys")
        wrap(l, "ipc_key_to_native_batch", "lookup_keys")
        wrap(s.InlineTransferStrategy, "prepare_native", "views")
        wrap(RustDramL1Manager, "lookup_native_prefix", "l1_reserve")
        wrap(RustDramL1Manager, "read_native_batch", "l1_read")
        wrap(RustDramL1Manager, "_finish_inline", "l1_finish")
        if hasattr(Packed, "lookup_tokens"):
            wrap(Packed, "lookup_tokens", "hash")
    wrap(s, "encode_tensors", "encode_envelope")
    wrap(wire, "_encode_frames", "encode_frames")
    main()


if __name__ == "__main__":
    server()
