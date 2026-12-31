# OSDB single-file experiment

[Download the 581-byte archive](result/osdb.kolm) or inspect its [local verification record](result/proof.json). The decoded file contains 10,085,684 bytes. This is a follow-up optimization of the generator published in [Yaniv Leviathan, Data Compression via Coding Agents, Appendix H](https://arxiv.org/pdf/2612.43157#page=17). The published result is 584 bytes. We had access to the Ruby listing and a Python generator from the earlier kit. This experiment does not measure independent discovery by a fresh agent.

| Component | Bytes |
| --- | ---: |
| KOLM v1 header | 50 |
| Python decoder | 51 |
| PAQ8PX v218 payload containing Ruby source | 480 |
| **Total** | **581** |

The payload encodes the database generator. It reproduces column permutations, numeric fields, dates, strings, record lengths and padding. The generator uses the published nine seeds. Alternate spellings for the shuffle, iteration and cumulative length calculation alter PAQ's predictions while retaining the same output. The Python program uses a temporary log file to keep codec messages off stdout. The archive counts every byte of the header, runner and payload. As in the paper, the fixed runtime and standard codec executables are external. This result requires PAQ8PX v218, Python 3, Ruby and a Linux shell. It is separate from the earlier shared BitLoom E ZIP.

## Reproduce on x86-64 Linux

Use a clean checkout with Git, Ruby, Python 3.10+, Bubblewrap with working user namespaces, g++ and zlib development headers. Run in the osdb directory. Build the public codec once before going offline.

```sh
git clone https://github.com/hxim/paq8px.git upstream
git -C upstream checkout --detach 397df34707fc33a6522038c611ed306484616ea4
cp -r upstream/src src
python3 buildpaq.py
echo '40444fdd1177a2f23df23b1a0b54405261ceb3f7e9a169c35b99191a9f67f1cc  result/osdb.kolm' | sha256sum -c -
python3 score.py result/osdb.kolm
python3 replay_osdb.py mask-16779265 replay
cmp replay/osdb.kolm result/osdb.kolm
```

The verifier executes the archive in a fresh Bubblewrap namespace. The only files it mounts are the system runtime and codec, plus the Ubuntu Ruby packages on Lightning. It pipes in the payload, captures stdout, and checks both size and SHA-256 against an external constant. The original file and experiment directories are inaccessible to the child. Keep assertions enabled. Only run trusted archives. The replay command writes the exact generator source to replay/winner.rb for inspection.

## Search history

The first Ruby implementation was derived from the kit. We then adapted the Appendix H approach, first varying expressions and names and then testing individual changes near the published listing. Search scores compare entire files. Only verified improvements are promoted. The ledger includes screened candidates, which are not all decoded individually. The original runner was 52 bytes in the early searches. The current 51-byte runner saves one byte on identical payloads.

| Stage | Verified bytes |
| --- | ---: |
| Initial one-line variant with 52-byte runner | 594 |
| First Lightning search, stopped early after invalid identifier rewrites | 587 |
| Scope-aware search on Lightning | 584 |
| Targeted search with 52-byte runner, mask 16779265 | 582 |
| Same mask with shorter runner | 581 |

The source of the targeted search is [target.py](target.py). Mask 16779265 selects bits 0, 11 and 24. The [first Lightning search](https://github.com/Sanjidh090/BitLoom/tree/35e0b24f4326f00563666365204627db734082ec/osdb) used a broader name replacement that could also change method names. The current code restricts those replacements. The run used this Codex session with local checks and one free four-vCPU Lightning Studio. No Gemini model was invoked. The exact model version of the session was not independently confirmed.

## Verification and timings

Lightning fetched the published archive with wget, confirmed byte equality with its independently built copy, and ran three isolated restores after all the search processes finished. Each run includes Bubblewrap startup, PAQ extraction, Ruby generation and the parent hash check.

| Host | Available CPU threads | Three runs in seconds | Median |
| --- | ---: | --- | ---: |
| [Local WSL](result/local-time.json) | 12 | 2.989, 2.507, 2.481 | 2.507 s |
| [Free Lightning Studio](result/lightning-time.json) | 4 | 13.251, 12.904, 12.957 | 12.957 s |

These timings describe this particular generator and runtime. Ruby versions, library paths and host scheduling differ. The data do not establish a general CPU speed ratio.

```sh
python3 timing.py result/osdb.kolm 40444fdd1177a2f23df23b1a0b54405261ceb3f7e9a169c35b99191a9f67f1cc
```

The on-Studio ledgers retained 191 initial, 959 scope-aware, 420 targeted and 200 column-order scores. These counts include ties and repeated candidates across searches. Seven order-search entries reached 581 bytes. The first verified winner is preserved here. All four ledgers are under lab/osdb-v1 in the Studio, in lightning, improved, targeted and order/permuted respectively. Only their summary and the winning artifact are published here.
