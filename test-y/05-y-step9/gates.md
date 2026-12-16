# L1 acceptance

[Method and sources](README.md)

|A vs y-step8 (line1)|Gate|Wins|Losses|Below −10%|Worst|Read ↑|Write ↑|Successful writes ↑|Batch latency ↓|Wins vs earlier Python|Wins vs earlier #59 (line2)|
|---|---|---|---|---|---|---|---|---|---|---|---|
|[Batch decode (line1)](decode/tables.md)|FAIL|80|82|3|-14.42%|🟢 +1.001× (+0.05%)|🔴 −1.01× (-0.74%)|🔴 −1.01× (-1.04%)|🔴 −1.01× (-1.12%)|154/154|154/162|
|[Lookup reuse (line1)](keys/tables.md)|FAIL|95|67|1|-16.09%|🔴 −1.001× (-0.11%)|🔴 −1.01× (-1.25%)|🔴 −1.02× (-1.56%)|🟢 +1.03× (+2.76%)|154/154|158/162|
|[Batch export (line1)](frames/tables.md)|PASS|74|88|0|-8.21%|🟢 +1.02× (+2.26%)|🟢 +1.02× (+1.65%)|🟢 +1.02× (+1.51%)|🟢 +1.02× (+1.94%)|154/154|157/162|
