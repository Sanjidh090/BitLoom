# OSDB single-file experiment

[Download the 580-byte archive](result/osdb-580.kolm) or inspect its [local verification record](result/proof-580.json). The decoded file contains 10,085,684 bytes. This is a follow-up optimization of the generator published in [Yaniv Leviathan, Data Compression via Coding Agents, Appendix H](https://arxiv.org/pdf/2612.43157#page=17). The published result is 584 bytes. We had access to the Ruby listing and a Python generator from the earlier kit. This experiment does not measure independent discovery by a fresh agent.

| Component | Bytes |
| --- | ---: |
| KOLM v1 header | 50 |
| Python decoder | 50 |
| PAQ8PX v218 payload containing Ruby source | 480 |
| **Total** | **580** |

The payload encodes the database generator. It reproduces column permutations, numeric fields, dates, strings, record lengths and padding. The generator uses the published nine seeds. Alternate spellings for the shuffle, iteration and cumulative length calculation alter PAQ's predictions while retaining the same output. The Python program uses a temporary log file to keep codec messages off stdout. The archive counts every byte of the header, runner and payload. As in the paper, the fixed runtime and standard codec executables are external. This result requires PAQ8PX v218, Python 3, Ruby, dd and a Linux shell. It is separate from the earlier shared BitLoom E ZIP.

## Reproduce on x86-64 Linux

Use a clean checkout with Git, Ruby, Python 3.10+, Bubblewrap with working user namespaces, g++ and zlib development headers. Run in the osdb directory. Build the public codec once before going offline.

```sh
git clone https://github.com/hxim/paq8px.git upstream
git -C upstream checkout --detach 397df34707fc33a6522038c611ed306484616ea4
cp -r upstream/src src
python3 buildpaq.py
echo 'c02bcd796333ac8ed29d6e5ecc265bd246b8bed339a3f5772d651d02c4566edb  result/osdb-580.kolm' | sha256sum -c -
python3 score.py result/osdb-580.kolm
python3 replay_osdb.py mask-16779265 replay
cmp replay/osdb.kolm result/osdb-580.kolm
```

The verifier executes the archive in a fresh Bubblewrap namespace. The only files it mounts are the system runtime and codec, plus the Ubuntu Ruby packages on Lightning. It pipes in the payload, captures stdout, and checks both size and SHA-256 against an external constant. The original file and experiment directories are inaccessible to the child. Keep assertions enabled. Only run trusted archives. The replay command writes the exact generator source to replay/winner.rb for inspection.

## Search history

The first Ruby implementation was derived from the kit. We then adapted the Appendix H approach, first varying expressions and names and then testing individual changes near the published listing. Search scores compare entire files. Only verified improvements are promoted. The ledger includes screened candidates, which are not all decoded individually. The original runner was 52 bytes in the early searches. The 51-byte runner redirected PAQ messages to a temporary file. Using dd in place of cat shortens that runner by one more byte. The 480-byte compressed payload stays identical.

| Stage | Verified bytes |
| --- | ---: |
| Initial one-line variant with 52-byte runner | 594 |
| First Lightning search, stopped early after invalid identifier rewrites | 587 |
| Scope-aware search on Lightning | 584 |
| Targeted search with 52-byte runner, mask 16779265 | 582 |
| Same mask with shorter runner | 581 |
| Same mask with dd input copy | 580 |

The source of the targeted search is [target.py](target.py). Mask 16779265 selects bits 0, 11 and 24. The [first Lightning search](https://github.com/Sanjidh090/BitLoom/tree/35e0b24f4326f00563666365204627db734082ec/osdb) used a broader name replacement that could also change method names. The current code restricts those replacements. The run used this Codex session with local checks and one free four-vCPU Lightning Studio. No Gemini model was invoked. The exact model version of the session was not independently confirmed.

## Current verification

The [580-byte artifact](result/osdb-580.kolm) passed isolated checks on local WSL and a free Lightning CPU Studio with the same archive digest and the same output digest. The original local check took 2.437 seconds. Lightning reported 20.572 seconds while another search was running. These are single observations.

## Earlier 581-byte benchmark

The [581-byte archive](result/osdb.kolm) and its [proof](result/proof.json) are retained so the timings below can still be reproduced.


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

## Follow-up search for 579 bytes

A fresh local pass retained the verified 580-byte archive. The [record search](result/record.jsonl) screened 480 combinations of field packing, record headers and padding. The [length search](result/lengths.jsonl) screened 360 variants of the delta table. Nine and eighteen entries respectively tied the baseline on size. These are screening counts and include the baseline in each search. Ties were not individually decoded. An earlier exploratory batch was excluded because the first field length must remain 14 even though its text is literal.

To repeat these screens from the same directory after building PAQ8PX, use fresh output directories.

```sh
python3 record.py 480 record-run
python3 lengths.py 360 419 length-run
```
