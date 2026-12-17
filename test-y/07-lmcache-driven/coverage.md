# Separate path check · Full

[Protocol](README.md) · [Counters and timestamps](raw/) · [Probe](probe.py)

Each configuration handled 69 full-hit reads, including warmups. Each hash configuration made 69 native prefix lookups, 69 transfer batch reads and 69 native read completions. Token runs used lists. Only #76 token reused 69 lookup prefixes.

After eight warmups per size, 15 requests contribute to each traced mean. The transfer column covers the CPU transfer_object_group call including dispatch, object handling and copies. The H2D direction label indicates a retrieve even on the CPU backend. The final column includes other Server work, RPC and client costs. Each row partitions the same wall time.

|Build and input|Chunks|Transfer input|Mean ms|Lookup + wait|Transfer|Remainder|
|---|---|---|---|---|---|---|
|y8-token|4|list|3.068|40.52%|16.84%|42.64%|
|y8-token|128|list|14.203|13.53%|65.80%|20.67%|
|y8-token|512|list|53.639|8.66%|66.12%|25.22%|
|y9-token|4|list|2.960|38.26%|15.01%|46.73%|
|y9-token|128|list|13.972|15.08%|65.85%|19.07%|
|y9-token|512|list|53.482|22.33%|66.33%|11.34%|
|y8-hash|4|RustTransferBatch|2.159|31.60%|19.56%|48.85%|
|y8-hash|128|RustTransferBatch|11.896|6.97%|80.47%|12.56%|
|y8-hash|512|RustTransferBatch|40.612|2.93%|91.04%|6.03%|
|y9-hash|4|RustTransferBatch|2.276|32.74%|19.18%|48.08%|
|y9-hash|128|RustTransferBatch|11.212|6.95%|80.89%|12.16%|
|y9-hash|512|RustTransferBatch|39.323|2.78%|91.12%|6.10%|
