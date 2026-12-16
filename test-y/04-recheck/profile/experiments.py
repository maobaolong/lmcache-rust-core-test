"""Client-only counterfactuals for a strictly serial benchmark. Never imported by the Server."""

import contextlib
import inspect
import io
import json
import sys
import warnings
import grpc
import torch
from lmcache.v1.transport import tensor_wire as wire
from lmcache.v1.client.transport.grpc_impl import client
import rpc

original_call = client.GrpcMultiprocessClient._call
original_frames = wire._decode_frames


def blocking(self, rpc, args, kwargs):
    # Keep ping, registration, seeding and streaming paths unchanged.
    if not isinstance(rpc.stub_method, grpc.UnaryUnaryMultiCallable):
        return original_call(self, rpc, args, kwargs)
    if all(
        self._rpc_methods[k] is not rpc
        for k in (
            "lookup",
            "wait_prefetch_status",
            "prepare_retrieve",
            "commit_retrieve",
            "end_session",
        )
    ):
        return original_call(self, rpc, args, kwargs)
    request = rpc.codec.request_encoder(args, kwargs)
    future = client.MessagingFuture()
    try:
        msg = rpc.stub_method(
            request, metadata=self._metadata, timeout=10, wait_for_ready=True
        )
        future.set_result(rpc.codec.response_decoder(msg))
    except grpc.RpcError as exc:
        future.set_exception(client.request_error(exc))
    return future


def build_batch_decoder():
    # Preserve the exact per-frame checks. Use one filter for the batch,
    # construct the requested dtype directly and keep the frame data alive.
    code = inspect.getsource(original_frames)
    i = code.index("        with warnings.catch_warnings():")
    j = code.index("    return tensors, total_bytes", i)
    code = (
        code[:i]
        + """        raw = torch.frombuffer(frame.data, dtype=dtype)
        tensors.append(raw.reshape(frame.shape))
"""
        + code[j:]
    )
    ns = dict(vars(wire))
    exec(compile(code, "batch-decoder.py", "exec"), ns)
    decode = ns["_decode_frames"]

    def batch(*args, **kwargs):
        with warnings.catch_warnings():
            warnings.filterwarnings(
                "ignore",
                message="The given buffer is not writable",
                category=UserWarning,
            )
            return decode(*args, **kwargs)

    return batch


batch = build_batch_decoder()
variants = ["stock", "batch", "blocking", "both"]
orders = [(0, 1, 3, 2), (1, 2, 0, 3), (2, 3, 1, 0), (3, 0, 2, 1)]


def run(backends, repeat, sizes, steps):
    assert torch.version.cuda is None
    trial = 0
    for block, order in enumerate(orders[:steps]):
        for lane in backends[:: (-1 if block % 2 else 1)]:
            for variant in order:
                wire._decode_frames = batch if variant in (1, 3) else original_frames
                client.GrpcMultiprocessClient._call = (
                    blocking if variant in (2, 3) else original_call
                )
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    rpc.bench(lane, repeat, sizes, trial)
                for line in out.getvalue().splitlines():
                    data = json.loads(line)
                    print(
                        json.dumps(
                            dict(**data, variant=variants[variant], block=block)
                        ),
                        flush=True,
                    )
                trial += 1


if __name__ == "__main__":
    if "--check" in sys.argv:
        import pytest

        wire._decode_frames = batch
        raise SystemExit(pytest.main(["-q", "tests/v1/transport/test_tensor_wire.py"]))
    if "--smoke" in sys.argv:
        run(["full"], 3, [4, 512], 1)
    else:
        run(["python", "full"], 55, [4, 128, 512], 4)
