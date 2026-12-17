"""Supplement the stock CLI after its timer and client close. Reuse the last hit."""
from pathlib import Path
import json
import time

from lmcache.cli.commands.bench.server_bench.client import ServerBenchClient
from lmcache.cli.commands.bench.server_bench.config import parse_args_to_config
from lmcache.cli.commands.bench.server_bench.helpers import _build_token_ids


def sample_hits(args, variant, round_id):
    client = ServerBenchClient(parse_args_to_config(args), lambda _: None, client_index=1)
    seq = args.end - 1
    tokens = _build_token_ids(seq, args.num_tokens)
    rows = []
    try:
        client.start()
        for i in range(110):
            start = time.monotonic_ns()
            req = client.create_request(seq, request_id=f"hit-{seq}-{i}", request_kind="warm", token_ids=tokens)
            assert req and req.num_full_tokens == args.num_tokens
            try:
                lookup = client.lookup(req)
                assert lookup.succeeded and lookup.is_full_hit
                transfer = client.retrieve(req, 0, req.num_full_tokens)
                assert transfer and transfer.succeeded and transfer.attempted_worker_ranks
                ready = time.monotonic_ns()
            finally:
                client.release_request(req)
            end = time.monotonic_ns()
            rows.append([lookup.latency_ms, transfer.latency_ms, (ready-start)/1e6,
                         (end-start)/1e6])
    finally:
        client.close()
    rec = dict(variant=variant, round=int(round_id), tokens=args.num_tokens,
               allocation=args.block_allocation, warmup=10, samples_ms=rows,
               columns=["lookup","retrieve","GPU-ready","through session release"])
    with Path("hits.jsonl").open("a") as out:
        print(json.dumps(rec), file=out)
    print("HITS", variant, round_id, args.num_tokens, args.block_allocation, len(rows))
