# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

class Consumer61:
    def _read_group(
        self, g_keys: list[ObjectKey], owners: "dict[ObjectKey, int] | None"
    ) -> list[torch.Tensor] | None:
        """Copy one group's prefetched chunks and release their read locks.

        Returns:
            The chunks, or None if any of them is missing.
        """
        if not g_keys:
            return []
        prefetched_keys: list[ObjectKey] = []
        try:
            read_ctx = self._storage_manager.read_prefetched_results(
                g_keys, l1_owners=owners
            )
            with read_ctx as maybe_memory_objs:
                if not maybe_memory_objs or len(maybe_memory_objs) != len(g_keys):
                    return None
                prefetched_keys = g_keys[: len(maybe_memory_objs)]
                chunks: list[torch.Tensor] = []
                for memory_obj in maybe_memory_objs:
                    if memory_obj.tensor is None:
                        return None
                    chunks.append(memory_obj.tensor.cpu().clone())
                return chunks
        finally:
            if prefetched_keys:
                self._storage_manager.finish_read_prefetched(
                    prefetched_keys, l1_owners=owners
                )
