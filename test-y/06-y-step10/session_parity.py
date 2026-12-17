"""Compare request prefixes with the Python Session on the same build."""
from dataclasses import replace
from random import Random

from lmcache.v1.common.custom_types import IPCCacheServerKey
from lmcache.v1.common.token_hasher import TokenHasher
from lmcache.v1.multiprocess.session import Session
from lmcache.v1.multiprocess.rust_backend.session import Session as PackedSession

rng = Random(76)
for size in (1, 2, 8, 31, 128, 256, 512, 1024):
    hasher = TokenHasher(size, "blake3")
    for trial in range(32):
        ref = Session(str(trial), hasher)
        got = PackedSession(str(trial), hasher)
        count = 12
        tokens = [0, 0xFFFFFFFF] + [rng.getrandbits(32) for _ in range(size * count - 2)]
        for step, chunks in enumerate((2, 1, 4, 6, 5, 9, 12)):
            # Replace the speculative suffix after a shorter read.
            cut = ref.num_chunks_processed * size
            if step in (2, 4, 6):
                tokens[cut:] = [rng.getrandbits(32) for _ in tokens[cut:]]
            request = IPCCacheServerKey.from_token_ids(
                "test", 1, None, tokens, end=count * size, request_id=str(trial)
            )
            ref.update_from_key(request)
            hashes = hasher.compute_packed_chunk_hashes(request.token_bytes)
            ref.remember_lookup_hashes(request.token_bytes, hashes)
            assert got.lookup_tokens(request, hasher) == b"".join(hashes)
            end = chunks * size
            part = replace(request, end=end)
            if step == 5 and trial % 2:
                part = replace(part, token_bytes=b"", chunk_hashes=b"".join(hashes[:chunks]))
            ref.update_from_key(part)
            assert got.inline_hashes(part)[:32 * chunks] == b"".join(ref.get_hashes(0, end))
            assert got.num_chunks_processed == ref.num_chunks_processed
            assert got.last_prefix_hash == ref.last_prefix_hash
            assert got.client_hashed_tokens == ref.client_hashed_tokens
        assert got.get_hashes(0, count * size) == ref.get_hashes(0, count * size)
    print(f"chunk_size={size} trials=32 transitions=224 passed")
