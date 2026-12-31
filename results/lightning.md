# Free CPU cross-check

The Lightning Studio ran on GCP with 4 CPUs and 15 GB RAM. The original start was 2026-12-31 19:33:10 UTC. The dashboard confirmed sleep by 20:41 UTC, within 68 minutes including setup and shutdown. No GPU or paid instance was selected.

The baseline B passed 12/12 in 318.636 seconds. The [trial ledger](lightning.txt) summarizes the notebook output for 11 stream families plus three mixer runs. The final ZIP was assembled locally. Lightning downloaded [the published E ZIP](https://github.com/Sanjidh090/BitLoom/blob/cc95d14fcf33db5dd81f06c31a186c4aeb86fe57/BitLoom-E.zip) with wget, checked its SHA-256, and independently ran verify.py with three workers. This summary was transcribed from cross.log in the notebook.

| Metric | Observed |
| --- | --- |
| Python and zlib | 3.14.7 and 1.3.2 on x86-64 |
| SHA-256 | 5f99bc67f6f3c5419cce0a1744e8d4d9fbc22b8092abe2b4c5684f7606b184ec |
| Bytes | 27,353,513 |
| External checks | 12/12 across 211,938,580 bytes |
| Exit | 0 |
| Restore wall time | 703.64 seconds |
| Peak sampled tree RSS | 3,376,480 KiB including shared pages |

The [local verification record](BitLoom-E.verified.json) includes every expected output digest. The [standalone checks](standalone.verified.json) ran locally. The hosted working notebook raised a save conflict, so the on-disk notebook may omit late cells. The repository notebook is a separate reproducible workflow.
