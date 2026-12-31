# Silesia lossless compression research handoff

**31 December 2026 · CPU only · Four hours total on one new Lightning AI Studio · 12 files**

The best verified result we have is **28,654,103 bytes**. The paper reports **21,891,409 bytes** across 12 standalone archives. We need to remove **6,762,695 bytes** to go strictly below that number. Start with `mozilla`. It accounts for about **40%** of the measured gap and supplied **837,430 bytes** of the improvement from A to B.

**What to take into the next session** — Copy `Silesia_Resume_Kit.zip`. It contains this document, the exact B archive, sources, measured results, hashes and small command-line tools. It can restore the entire corpus offline. The quoted 28,654,103 bytes are the size of the inner `Silesia_B.zip` alone. The transfer kit is deliberately larger.

## Navigation

- [1. Current state and the next decision](#1-current-state-and-the-next-decision)
- [2. Start here](#2-start-here)
- [3. Exactly what constitutes a win](#3-exactly-what-constitutes-a-win)
- [4. Evidence and what each number means](#4-evidence-and-what-each-number-means)
- [5. How B actually works](#5-how-b-actually-works)
- [6. Reproduce, change one thing, then verify](#6-reproduce-change-one-thing-then-verify)
- [7. Experiment queue, in priority order](#7-experiment-queue-in-priority-order)
- [8. Specification for the autonomous controller](#8-specification-for-the-autonomous-controller)
- [9. Troubleshooting](#9-troubleshooting)
- [10. What was tested for this handoff](#10-what-was-tested-for-this-handoff)

## 1. Current state and the next decision

| Item | Actual state |
|---|---|
| Data | All 12 official Silesia files, 211,938,580 bytes. Each length and SHA-256 matches the paper's published list. |
| Best working archive | B passed a fresh restore. Every output was also compared byte for byte with the downloaded originals. |
| Earlier work | Generic codecs, a hybrid archive and the two requested custom attempts A and B are complete. This is a continuation from B. |
| What is ready | Recovery, profiling, regeneration of intermediate inputs, individual ZPAQ trials, repacking, independent hash checks and a foreground time guard. |
| What remains to build | A controller that proposes experiments based on results, schedules them, records failures, and promotes only verified complete winners. There is no unattended optimizer running. |
| Remote state | No Lightning Studio was created, no job launched and no credits spent by this work. The prior assistant could see a screenshot of the signed-in dashboard. Its controllable browser received a regional denial. The signed-in in-app tab was unavailable for control. |
| Constraints | Use a **new CPU-only Studio** for the remote run. Leave existing Studios alone. Four hours covers the whole instance session, including setup, retries, final verification, result collection and shutdown. No GPU, external model API or added spending authority is assumed. |
| Uncertainty | The future Studio's processor count, memory, pricing, quota and toolchain are unknown. Check them at run time. A package and a plan do not establish a new result. |

### Copy this brief to the next coding agent

> Read this handoff and inspect the companion kit before changing anything. Continue the Silesia lossless experiment from the verified B archive. Build a time-bounded, restartable CPU experiment controller, then use the authorized instance window to search for smaller complete archives. Preserve the current winner. Begin with Mozilla executable structure and Samba code tables, then Webster and OOffice. Use measured bytes to revise that order. Test the inverse after every change, include all decoder and side information, and independently restore every final candidate from an empty directory. No network or original data during decoding. Log rejected hypotheses and measured costs. Keep the shared-ZIP and independent per-file comparisons separate. Report the exact byte count, change from B, remaining gap, 12 checks, runtime, maximum memory observed and output locations. Return the best verified archive and the experiment log even if the target is missed. Stop the new Studio within the original four-hour window. If you cannot access the authorized Studio, prepare the controller and run local sanity checks without claiming a remote run.

## 2. Start here

### If you have the kit

Use an x86-64 Linux environment. The baseline needs Python 3.10 or newer with the standard library, zlib and lzma, a C++17-capable GNU compiler, POSIX tools and a writable directory where compiled programs can run. The time guard uses GNU `timeout`. Use a private workspace. Allow several GB of free disk, preferably 5 GB or more for concurrent candidate directories. Keep secrets and unrelated project data out of the execution environment. Inspect source before executing it. The helpers check correctness and **do not sandbox code**.

Prepare the controller and read this file before starting the paid or quota-limited clock where possible. Once the new instance starts, record the UTC start immediately. If you already spent time opening the terminal or uploading, count that too.

```bash
# Run from the directory containing the kit. Choose a fresh destination.
python3 -m zipfile -e Silesia_Resume_Kit.zip silesia-lab
cd silesia-lab
sha256sum -c KIT.sha256
python3 check.py
uname -m
g++ --version | head -n 1
python3 -c 'import os,sys,zlib,lzma; print(sys.version, zlib.ZLIB_RUNTIME_VERSION, len(os.sched_getaffinity(0)))'
command -v timeout
df -h .
free -h
for f in /sys/fs/cgroup/cpu.max /sys/fs/cgroup/memory.max /sys/fs/cgroup/memory.current
do
  if test -r "$f"; then printf '%s ' "$f"; cat "$f"; fi
done
```

`python3 check.py` by itself validates the pinned B SHA-256, ZIP CRCs and original-file manifest. It does **not** decode. Stop on any mismatch. Use the smallest effective CPU and RAM limits from the Studio, affinity and cgroup data. Start with one worker when memory is uncertain. The previous successful four-worker run does not establish safe concurrency on a new machine.

### Start the four-hour guard once

This example is for a Studio that has already been running five minutes. **Replace 300** with the actual elapsed seconds rounded up. For local inspection outside the instance, skip initialization and run the inner commands directly. If `session.json` exists, resume via `status` and keep the same deadline.

```bash
python3 window.py init --elapsed-sec 300
python3 window.py status
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
set -o pipefail
python3 window.py run --reserve-sec 2400 -- \
  python3 check.py --work baseline --jobs 1 2>&1 | tee baseline.log
```

A successful run writes `baseline/decoded/` with exactly 12 files and `baseline/verification.json` with elapsed time, versions and score. The output directory must be new. Raise `--jobs` only after checking resources. Before the next step, expect `PASS   12/12 external SHA-256 checks, 211,938,580 original bytes`. If interrupted, preserve the log, inspect the failure, and use a different work directory. To recheck completed outputs quickly, run `python3 check.py --check-dir baseline/decoded`.

`window.py` writes an exclusive clock file beside itself. It subtracts the requested reserve and 30 seconds of safety margin, then runs the command with a timeout and a 10-second kill grace. It covers foreground jobs launched through it. It cannot turn off a Studio, enforce memory limits, prevent detached workers, or track commands started elsewhere. Keep processes in the foreground, watch the real deadline and configure a platform stop timer if available. Verify the Studio is stopped at the end. **Never restart the four-hour allowance after a crash.**

### If you have only the handoff and the previously saved B archive

Obtain `Silesia_B.zip` from the original conversation or saved files. The original Silesia download alone gives you the corpus but lacks our custom decoder and fitted coefficients. These commands are independent of the kit's Python wrappers.

```bash
echo '8c545ccf330201e6c349d80aabe296f0a3eb78f391ba3b98eeddf6d0d9f20477  Silesia_B.zip' | sha256sum -c -
python3 -m zipfile -e Silesia_B.zip B
python3 B/restore.py --jobs 1
(cd B/decoded && sha256sum -c ../SHA256SUMS)
wc -c B/decoded/*
```

For independent provenance, the [original Silesia ZIP](https://sun.aei.polsl.pl/~sdeor/corpus/silesia.zip) we retrieved was 68,182,744 bytes with SHA-256 `0626e25f45c0ffb5dc801f13b7c82a3b75743ba07e3a71835a41e3d9f63c77af`. A repackaged distribution might have a different ZIP digest. Use the **12 individual hashes** as the acceptance criterion. Never give a candidate decoder access to the originals. If comparing to a separately obtained ZIP after decoding, use the trusted parent process.

```bash
python3 - <<'PY'
from pathlib import Path
from zipfile import ZipFile
out = Path('baseline/decoded')  # use B/decoded for the archive-only route
with ZipFile('silesia.zip') as z:
    names = [i.filename for i in z.infolist() if not i.is_dir()]
    if len(names) != 12 or set(names) != {p.name for p in out.iterdir()}:
        raise SystemExit('Unexpected names or count')
    for name in names:
        if (out / name).read_bytes() != z.read(name):
            raise SystemExit('Mismatch in ' + name)
print('All 12 outputs equal the independently downloaded originals')
PY
```

## 3. Exactly what constitutes a win

Use integer bytes for decisions. Decimal MB equals 1,000,000 bytes. Compute corpus bits per byte as `8 × complete_archive_bytes / 211938580`. A simple average of 12 file rates weights tiny and large files equally and gives a different result.

| Milestone | Largest acceptable integer size | Savings needed from B |
|---|---:|---:|
| Improve on B | 28,654,102 | 1 |
| Below the paper's summed oracle size | 27,936,305 | 717,798 |
| Below one bit per original byte | 26,492,322 | 2,161,781 |
| Beat the paper's summed agent size | 21,891,408 | 6,762,695 |

A tie with the paper saves 6,762,694 bytes. B is 30.89% larger than that target. Closing the gap requires a reduction of roughly 23.60% of B. **21,891,409 is a measured benchmark. The Shannon limit depends on the source model.** The known compressed archives give achievable lengths under their respective decoding conventions. An empirical byte distribution or finite-order context estimate does not determine a universal minimum for this single dataset.

### Keep two scoreboards

**Track A — practical continuation.** Measure the actual finished shared ZIP, including ZIP metadata, source, coefficients, models, dictionaries, side streams, checksums and decoder. Count every byte that travels with it. The existing B archive bundles ZPAQ source once. Preserve that convention for a like-for-like comparison against B. A smaller shared ZIP is a practical success. Crossing the paper's numerical threshold in this track warrants a clearly labeled size comparison.

**Track B — paper-style evaluation.** The reference is [Yaniv Leviathan, Data Compression via Coding Agents, arXiv 2612.43157v1](https://arxiv.org/pdf/2612.43157), especially Sections 2–3.3, Table 1 and Appendices B, D, H, K and L. Sum twelve independently decodable artifacts. Each pays for its own header, program and payload. Each must work without state or bytes from the other eleven. The paper's full header can be represented with Python `struct.pack("<4sBBQ32sI", b"KOLM", 1, 0, len(raw), hashlib.sha256(raw).digest(), len(code_utf8))`. Its length is 50 bytes. Append the UTF-8 decoder and then the payload. The decoder reads the payload on standard input and emits only the target bytes on standard output.

The paper permits a fixed runtime. **ZPAQ is absent from its executable list.** A ZPAQ-dependent entry would have to count its own usable implementation or switch backends. Do not treat a system install as a free dictionary or decoder. The paper uses offline verification, a restricted filesystem, per-file resource limits and a much larger potential aggregate search budget. Four hours per file is up to 48 hours across twelve sequential runs. Our budget is four hours **total**, and B benefits from prior work and published ideas. A matching format alone cannot establish a matched experimental protocol. Report any differences in runtime, budget, isolation or access to prior solutions.

## 4. Evidence and what each number means

### Locally measured history

| Method | Total bytes | Bits per byte | Accounting |
|---|---:|---:|---|
| Zstandard level 9 | 59,182,131 | 2.233935 | Sum of 12 streams |
| bzip2 level 9 | 54,506,769 | 2.057455 | Sum of 12 streams |
| Zstandard ultra 22 | 52,363,658 | 1.976560 | Single-threaded streams |
| Brotli quality 11 | 49,564,563 | 1.870903 | Window 24 |
| xz level 9 extreme | 48,456,004 | 1.829058 | Single-threaded streams |
| PPMd | 47,556,530 | 1.795106 | Variant I, order 16, 256 MiB |
| ZPAQ 7.15 level 5 | 39,112,599 | 1.476375 | Twelve inner archives |
| Hybrid | 35,314,210 | 1.332998 | ZIP with generator for OSDB, transformed SAO and ten ZPAQ archives |
| A | 29,726,175 | 1.122068 | First specialized ZIP |
| **B** | **28,654,103** | **1.081600** | **Best verified complete ZIP** |

B saved 1,072,072 bytes over A, about 3.61%. A separated executable sections, structured chemical records, text and image residuals. B improved instruction prediction and metadata, conditioned text models, refined star coding and changed the image predictor. The B recovery script and `layout.json` inside the actual ZIP are authoritative. Earlier packers relied on temporary absolute paths and are unnecessary for recovery.

The empirical zero-order entropy was 5.192040 bits per byte and the within-file first-order estimate was 3.842735, weighted by bytes and transitions respectively. Zstd level 9 already beat both. That is consistent with longer-range dependencies. For context, the earlier Canterbury check covered 11 files totaling 2,810,784 bytes. Its corresponding estimates were 3.628765 and 2.708497, with Zstd level 9 using 597,255 bytes. Do not add Canterbury to the Silesia objective.

### External comparison only

| Source | Total bytes | Interpretation |
|---|---:|---|
| Paper, Table 1, agent column | 21,891,409 | Exact sum of the 12 Silesia entries |
| Paper, Table 1, oracle column | 27,936,306 | Per-file best reported baseline including CMIX on XML |
| PAQ8PX project README, v217 -12L | 27,682,006 | Published comparator |
| PAQ8PX project README, v218 -12L | 27,541,219 | Published comparator |
| Same README, Precomp 0.4.7 -cn and CMIX v21 with dictionary | 28,261,094 | Composite pipeline with dictionary |

Local full-corpus PAQ8PX v217 and CMIX attempts failed on memory allocation. Never cite a partial output, an empty file or a README total as a successful run here. The external README figures come from the previously downloaded PAQ8PX source snapshot `397df34707fc33a6522038c611ed306484616ea4`. Per-file entries are in `evidence/external_readme.csv`. The published pipeline with a dictionary has different side-information assumptions. The paper's oracle and the README use different configurations. Use `27,936,306` for the paper's oracle. An earlier PAQ-only calculation gave 27,937,827 because it used 244,895 bytes for XML in place of the reported CMIX value of 243,374.

### Where the bytes are

Assigned bytes are the compressed sizes of relevant ZIP members, including each file's side streams. OSDB is represented by its generator. All other decoder code, shared libraries, documentation, manifest and container overhead are collected in the last row. For example, the raw inner `compact.zpaq` occupies 4,165,500 bytes and its outer ZIP member occupies 4,165,734 bytes. The distinction matters. **The table diagnoses opportunities. These assigned sizes are not independently decodable file scores.**

| File | Original | A assigned | B assigned | Paper agent | B minus paper |
|---|---:|---:|---:|---:|---:|
| mozilla | 51,220,480 | 8,890,972 | 8,053,542 | 5,362,054 | 2,691,488 |
| samba | 21,606,400 | 2,481,539 | 2,481,539 | 1,536,752 | 944,787 |
| webster | 41,458,703 | 5,460,569 | 5,358,322 | 4,605,190 | 753,132 |
| ooffice | 6,152,192 | 1,766,801 | 1,766,801 | 1,183,044 | 583,757 |
| nci | 33,553,445 | 672,821 | 671,425 | 196,465 | 474,960 |
| reymont | 6,627,202 | 814,800 | 814,800 | 485,816 | 328,984 |
| dickens | 10,192,446 | 2,095,026 | 2,088,497 | 1,788,433 | 300,064 |
| sao | 7,251,944 | 2,174,728 | 2,054,106 | 1,852,689 | 201,417 |
| mr | 9,970,564 | 1,438,207 | 1,429,556 | 1,260,632 | 168,924 |
| xml | 5,345,280 | 326,592 | 326,592 | 204,763 | 121,829 |
| x-ray | 8,474,240 | 3,462,787 | 3,461,411 | 3,414,987 | 46,424 |
| osdb | 10,085,684 | 801 | 801 | 584 | 217 |
| Other code and ZIP overhead | — | 140,532 | 146,711 | Included per file | 146,711 |
| **Total** | **211,938,580** | **29,726,175** | **28,654,103** | **21,891,409** | **6,762,694** |

B's assigned members total 28,507,392 bytes. The remaining 146,711 consists of 142,513 compressed member bytes and 4,198 ZIP framing bytes. Of those compressed member bytes, 126,006 cover ZPAQ source and its license. Removing a README or shortening names cannot close this gap.

The top four differences sum to **4,973,164 bytes**, or **73.54%** of the gap. Even if those four hit the paper's exact sizes with no new overhead, B would still be **23,680,939 bytes**. Plan multiple independent advances. Use the paper’s scores as targets. Only a measurement can establish the savings from any particular transform.

## 5. How B actually works

`restore.py` creates a fresh output directory, compiles ZPAQ, extracts 11 archives with one thread each, copies the side files, compiles the image and astronomy decoders, and follows `layout.json`. It checks the twelve SHA-256 values, then removes intermediates from the output. Use `streams.py` or `regenerate.py` if you need those intermediate inputs. The filename `compact` is renamed to `alpha` during Mozilla reconstruction. Reusing a dirty directory can silently select the wrong branch in `moz2.py`.

| Inner stream | Raw bytes | ZPAQ bytes | Seed method | Inverse or consumer |
|---|---:|---:|---|---|
| compact | 24,230,128 | 4,165,500 | binary | `alpha.adjust` via `moz2.py` |
| dynamic | 19,558,080 | 1,997,814 | 5 | `moz.fields` and `dynamic.alter` |
| icons | 9,163,458 | 965,333 | 5 | `jar.py` reconstructs `mjar` |
| mrest | 4,728,988 | 924,727 | 5 | `moz2.py` reads the record map and remaining bytes |
| tarpack | 30,836,278 | 2,481,858 | 5 | `tarx.undo` |
| webster.words | 29,903,824 | 5,323,912 | text | `words.py` plus `webster.side` |
| dickens.words | 9,958,227 | 2,073,418 | text | `words.py` plus `dickens.side` |
| ooffice | 6,152,192 | 1,766,555 | 5 | Direct output |
| c2 | 4,612,365 | 671,438 | 5 | `compactchem.undo2`, then `chem.dec` |
| pdf | 4,499,249 | 814,761 | 5 | `pdfx.dec` |
| xml.p | 3,876,962 | 326,696 | 5 | `small.xml` in reverse |

The two long custom ZPAQ method strings are recorded verbatim in `methods.json`. The aliases `binary` and `text` refer to B's exact method strings. `seed` resolves by stream name. `streams.json` pins each input length and SHA-256. `members.csv` inventories all 44 B members, both byte counts and individual hashes. ZPAQ archives carry their model information. If a change only replaces a ZPAQ method, the member can usually be swapped without editing the inverse. If the input representation changes, supply the inverse as well.

**The other four originals** use a generator for `osdb`, two arithmetic-coded image payloads with separate fitted coefficient files for `mr` and `x-ray`, and two star-catalog streams for `sao`. Their data and code are in B. No external model download is needed.

## 6. Reproduce, change one thing, then verify

The commands below assume the kit root, an initialized instance clock and a successful `baseline`. On a separate local test machine, remove `python3 window.py run … --` to run the underlying command directly. The examples are independent. Running all of them is unnecessary.

### A. Establish a packaging control and inspect the data

```bash
python3 window.py run -- python3 repack.py control.zip
python3 window.py run -- python3 diagnose.py baseline/decoded inventory.json
```

A no-change repack yielded 28,654,103 bytes here. Its SHA-256 differs from B because the repacker fixes member timestamps. Compare against the local no-change control as well as B. Inspect `evidence/structure.json` for the saved inventory. It lists file counts, sections, large entries, repeated contents and extension totals for the high-priority archives.

### B. Reproduce a small trial

```bash
python3 window.py run --limit-sec 900 -- \
  python3 streams.py xml.p --method seed --trial trials/xml-control
cat trials/xml-control/trial.json
python3 window.py run -- python3 repack.py xml-control.zip trials/xml-control/xml.p.zpaq
```

This control checks reproducibility. The tested input was 3,876,962 bytes, the recovered stream was identical, and the inner archive matched B's 326,696-byte length. Re-encoding can change metadata such as timestamps. In one control the outer ZIP differed by two bytes. Do not treat small metadata fluctuations as model improvement. The helper uses a separate destination for each trial, verifies decoded bytes, records the method, time and SHA-256, and leaves the log in that trial directory. An inner pass says nothing about the full archive until final verification.

For an actual method experiment, choose one new method on a named stream. This illustrative trial will consume CPU time. It was not executed during handoff preparation.

```bash
python3 window.py run --reserve-sec 2400 --limit-sec 1800 -- \
  python3 streams.py tarpack --method text --trial trials/tarpack-text-001
```

The first call compiles ZPAQ into `cache/` and extracts a pristine stream. Later calls validate its hash before use. Use your own fresh cache if the previous binary is untrusted or you changed compilers. `--method` also accepts standard levels 0–5 and restricted custom `x…` strings. The helper validates syntax only at a basic level. Restrict memory use before testing new models. Never append a trial to an existing ZPAQ archive, which can preserve prior revisions.

### C. Recreate the forward transform from originals

```bash
# Selected original filenames, with a new destination
python3 window.py run -- python3 regenerate.py baseline/decoded forward-moz mozilla
# Or regenerate all twelve paths once if useful
python3 window.py run -- python3 regenerate.py baseline/decoded forward-all
```

`regenerate.py` extracts a private copy of the B source in `WORK/code`, links `WORK/d` to the originals and writes under `WORK/raw`. Its checks cover the eleven original pre-ZPAQ streams, selected side files and the OSDB generator. It reuses the two stored image coefficient sets. It does not refit coefficients, rerun a search or recreate timestamps. Keep this encoder workspace separate from verification. `raw/` contains extra intermediates and compiled programs. Package only explicitly intended files.

### D. Build one combined candidate and verify it

```bash
# Example after the tarpack experiment. Substitute your actual winning members.
python3 window.py run -- python3 repack.py candidate-001.zip trials/tarpack-text-001/tarpack.zpaq
python3 window.py run --reserve-sec 600 -- \
  python3 check.py --archive candidate-001.zip --work verify-001 --jobs 1 \
  2>&1 | tee verify-001.log
cat verify-001/verification.json
sha256sum candidate-001.zip
```

`repack.py` always starts from B. **Pass every accepted change together** when combining trials. It uses the basename of each supplied file as its ZIP member name. For a custom representation include the payload, inverse, any modified `layout.json` or `restore.py` and side information. Remove superseded members explicitly using `--drop OLDNAME`. The helper refuses duplicate basenames, protected manifest or license changes, and existing output paths. Its CRC check only validates the container.

Run a new decoder only after review in an isolated environment. The parent verifier should read the original reference hashes outside that environment, keep the original corpus inaccessible during decoding, and reject extra files, missing files, wrong lengths or mismatched hashes. For an isolated decoder run, copy the twelve outputs back and use `python3 check.py --check-dir PATH` in the trusted parent. A fresh directory by itself provides no security boundary. Keep the original B file unmodified even when a new winner is found.

## 7. Experiment queue, in priority order

Everything labeled **next** below is a hypothesis. The observations describe the actual B source, measured intermediate sizes or saved corpus inventory. For any design that introduces a new stream, compare the sum of its payload, its exception stream, its metadata and the incremental decoder bytes with the previous packaged result.

### 7.1 Mozilla — start here

**Observed.** The TAR contains 525 regular files. Shared objects total 44,302,336 bytes. Exact repeated regular-file contents account for just 60,052 bytes before compression. Executable `.text` accounts for 24,230,128 bytes, `.dynstr` for 3,915,136, `.rel.dyn` for 3,843,728, `.rdata` for 2,818,688 and `.dynsym` for 2,491,712. The largest object is `libgkcontent.so`. These are raw sizes. Measure compressed residuals before estimating savings.

**B.** `sections.py` recognizes little-endian Alpha ECOFF records. `moz.py` splits sections, transposes fields, computes selected differences and reconstructs symbol hash tables. `alpha.py` models instruction operands using addresses and prior instructions. `dynamic.py` predicts symbol fields. `jar.py` selectively unpacks reversible GIF data. `moz2.py` reassembles the original order, recreates accepted raw Deflate entries and restores the hashes. In this run the GIF pass selected 757 pieces. The current binary method took the same 24,230,128-byte instruction representation from 4,336,269 to 4,165,500 inner bytes.

**Next.**

1. Decode the top six opcode bits of each aligned instruction. Benchmark splitting the remaining fields by instruction family. Begin with a literal fallback and one frequent family. Reassemble the 32-bit words exactly before invoking the existing address inverse. Keep non-instruction bytes opaque.
2. Compare immediate deltas relative to program counter, symbol address and previous same-class operand. Use a deterministic selection rule or include all selection bits. Preserve uncommon and misclassified words with a reversible escape.
3. For `dynamic`, compare section-wise streams against one combined stream. Try `.dynstr` prefix coding and model `.rel.dyn` with previous address and type. Inspect equal strings across objects within this single input. Include the ordering map.
4. Use at least two large libraries and a group of small objects for screening. A section boundary or global pointer incorrectly reused across objects can pass a one-library test. Check the full 51,220,480-byte file after each promising variant.

**First low-risk experiment.** Regenerate `compact`. Preserve B's `alpha.adjust`. Add only an invertible opcode/operand rearrangement before the ZPAQ step, then undo it immediately before the existing `compact` to `alpha` rename. Compare original ordering and rearrangement using the same method. Retain the improved representation only after the extra inverse code is charged.

### 7.2 Samba — attack deterministic text tables

**Observed.** There are 1,457 regular files. The largest entries include `CP936.TXT` (839,370 bytes), `CP949.TXT` (807,995), `UnicodeData-Latest.txt` (636,043) and `CP950.TXT` (522,724). C sources account for 6,620,693 bytes. Plain exact duplicates account for only 93,137 raw bytes.

**B.** `tarx.transform` groups entries and accepts GIF and PDF transforms only when re-encoding yields the original bytes. The reference pass processed 745,665 GIF bytes and 411,640 PDF bytes. The 21,606,400-byte TAR expands to a 30,836,278-byte representation, then falls to 2,481,858 bytes with ZPAQ.

**Next.** Parse the code-page mapping columns into integer sequences, preserve headers and comments, predict runs and encode deviations. Derive repeated character names from the Unicode table already present inside this same TAR. Include exceptions for missing rows, alternate spelling, comments, case, line endings and spacing. Do not consult the host's Unicode tables as an uncounted dictionary. Measure whether source headers or documentation contain repeated material that can be regenerated from other entries. Never execute archived code or build scripts. Verify exact TAR ordering, offsets, padding and original checksums.

### 7.3 Webster — the published agent's weakest relative result

**Observed.** Webster is the one file on which the paper's oracle was smaller than its agent, by 243,683 bytes. In B the side file occupies just 34,128 inner bytes. The word stream costs 5,323,912. Optimizing line-wrap flags alone has little upside.

**B.** `words.py` separates paragraph and wrap decisions from word text. It chooses a wrap threshold per 4,096 boundaries and stores deviations with LZMA. A learned tag table is serialized for Webster. The text model saved 102,062 inner bytes versus the earlier word-stream archive.

**Next.** Parse headword, pronunciation, part of speech, definition and examples. Try making headword repetitions refer to earlier entries, coding pronunciation markers separately, and conditioning on field type. Preserve capitalization, punctuation and malformed entries. Test a tag remap that avoids collisions with literal bytes. Screen contiguous samples across the alphabet. Compare the new model against the existing transformed text on identical slices.

### 7.4 OOffice — the negative result matters

**Observed.** The PE image has 5,283,840 bytes of `.text` at offset 4,096. `.rdata` starts at 5,300,224 and `.reloc` at 5,914,624. See `evidence/structure.json` for size, file offset and relative virtual address. The file offset and virtual address can differ.

**B.** It ships unchanged after ZPAQ level 5. The previous address and relocation pass in `small.office` gave **2,044,162** inner bytes. The custom binary method tested on OOffice gave **1,953,962**. Both lost to **1,766,555**.

**Next.** Split by actual PE sections. Identify relocation-backed pointers and predict targets relative to section bases. Evaluate code, relocation and read-only-data transforms separately to find the regressing part. Ensure the downstream codec does not redo an already applied branch transform. Require exact reassembly before coding. Never run the executable.

### 7.5 NCI — substantial remaining structure

**Observed.** The 33,553,445-byte file has 8,964 records. The intermediate `c2` stream has 16 length-prefixed fields including a 927,820-byte header field, a 385,442-byte SMILES field and 71,712 bytes of literal record hash values.

**B.** `chem.py` stores parent-relative coordinate residuals, graph links, signs including negative zero, metadata and other literal fields. `compactchem.py` maps common atom and bond records to IDs and treats frequent angles specially. The second transform improved the inner stream only from 673,049 to 671,438 bytes.

**Next.** Measure compressed field costs first. Try predicting repeated formatting and record numbering, then predict the textual graph description from the supplied record structure with literal correction spans. Preserve exact record delimiters, order, signs and whitespace. Keep opaque record identifiers as data. The target is reversible file representation.

### 7.6 Reymont and Dickens — message versus formatting

**Reymont.** `pdfx.py` separates PDF text arrays, frequently repeated spacing values and unmodified bytes. The grouped second representation in `reference/typeset.py` cost 817,555 bytes versus 814,761 for B's `pdf` stream, before extra decoder code. A new attempt should examine font-specific advance widths, repeated layout operations, object offsets and cross-reference tables. Preserve raw syntax, escapes, line endings and fallback regions.

**Dickens.** The B inner stream cost 2,073,418 plus 14,968 side bytes. A raw level-5 archive used 2,094,748. The gain is small. Try identifying book boundaries, reversible quotation normalization or paragraph-specific widths. Charge the original-order map and all exception positions. A dictionary learned from the text must be serialized or recreated from already decoded bytes.

### 7.7 SAO, MR and X-ray — fast native-code opportunities

**SAO.** A 28-byte header precedes 258,997 records in `<dd2shff` format. `star2.py` predicts coordinate and motion values and preserves exact floating-point bit corrections. `astro.cpp` codes the higher fields into 1,179,361 bytes and `low.aux` stores 874,115 bytes. Test separate noise classes for fields or local density contexts. Do not assume low bits are compressible. Preserve signed zero and verify the original IEEE bytes. Fixed zone boundaries are coded in the decoder and count.

**MR.** A 9,092-byte prefix is followed by 19 planes of 512 × 512 little-endian 16-bit samples. B has 127 offsets and 7 coefficient groups. Test causal pixels from an earlier plane and contexts for low-intensity backgrounds or edges. Check plane boundaries and top/left padding. A 3D predictor must not read future samples.

**X-ray.** A 240-byte prefix precedes 1,900 × 2,230 little-endian 16-bit samples. The final B coefficients have 48 offsets and 9 groups. A more elaborate phase grouping produced 3,459,564 data bytes plus 7,256 parameter bytes, compared with 3,459,217 plus 1,964 in B. Retain the smaller combination unless fresh measurements overturn it.

**Native test recipe.** Both image paths use `image.cpp`. From the kit root, create a sibling `d` link for the encoder's relative input path. For a quick trusted local reproduction inside the instance budget, place the following in a foreground shell script and invoke it through `window.py run`.

```bash
set -eu
mkdir -p native
ln -s "$(pwd)/baseline/decoded" native/d
mkdir native/first
cp baseline/image.cpp baseline/mr.par baseline/x-ray.par native/first/
cd native/first
g++ -O3 -ffp-contract=off -std=c++17 image.cpp -o image
for name in mr x-ray
do
  ./image e "$name"
  cmp "$name.ac" "../../baseline/$name.ac"
  ./image d "$name"
  cmp "$name" "../d/$name"
done
```

These commands reproduced both B payloads exactly here. For a changed model, remove only the comparison to the old `.ac` file, then compare the **decoded original** and account for the new `.ac`, `.par` and `image.cpp`. A shared source change requires testing **both** images. `reference/train.py` and `reference/fit2.py` are historical NumPy fitting scripts. They use relative paths and different grouping rules. The exact B coefficients are the shipped `.par` files. Avoid replacing them accidentally.

### 7.8 XML and OSDB — avoid disproportionate effort

**XML.** This is a TAR with 21 XML files. `small.xml` substitutes predictable closing tags. Start with `stats1.xml`, `stats2.xml` or `tpc.xml` and separate numeric columns, tag structure and literal text. A standard XML serializer may change quotes, whitespace, escaping or attribute order. Decode exact original bytes. The entire measured gap here is about 122 KB.

**OSDB.** `generate.py` is a Python adaptation of the paper's Appendix H. It reconstructs the target from a deterministic data generator. It contributes 801 compressed member bytes. Credit this prior work in future reports. It is not an independent discovery. Optimizing the source further offers negligible benefit to the overall score.

## 8. Specification for the autonomous controller

The proposed controller is the next engineering task. It should combine reversible program changes with parameter search. A loop that only varies compression levels will miss most of the structural opportunities. Use the existing tools as building blocks, and keep a separate trusted evaluator.

### Suggested wall-clock plan

| Elapsed minutes | Work | Exit condition |
|---|---|---|
| 0–20 | Check machine, verify B, profile memory and time, initialize state | A recoverable baseline with measured speed |
| 20–50 | Rank section costs, prepare representative slices, check forward and inverse transforms | Comparable control results and at least two distinct ideas |
| 50–135 | Run Mozilla and Samba variants, screen quickly and evaluate full files for promising candidates | At least one measured decision per family |
| 135–180 | Redirect effort by measured gain per minute, test Webster, OOffice or fast native candidates | Shortlist of compatible replacements |
| 180–200 | Combine improvements, test interactions and freeze the best candidate that can finish in time | A complete ZIP and a rollback point |
| 200–230 | Clean decode with external verification and result collection | Exact bytes, twelve checks and evidence |
| 230–240 | Save artifacts, stop workers and shut down the new Studio | Confirmed stopped instance |

This is a suggested schedule. Move the freeze earlier if the machine is slow. Let `T` be measured full recovery seconds. Reserve at least `max(2400, ceil(1.5 × T) + 600)` seconds before launching further exploratory work. Increase it if a candidate is slower than B. On this host a four-worker restore took 370.014 seconds. A one-worker machine may need much longer. A completed seed remains the fallback even if no later candidate finishes.

### Search and evaluation loop

1. **Register the baseline.** Pin the seed, original hashes, compiler version, host architecture, clock, model strings, and deterministic random seed. Store the chosen archive digest separately from its path.
2. **Measure the problem.** Rank by absolute bytes, then estimate which structure can be removed. For TAR archives sample complete members. For columns sample aligned records. For image predictors preserve a causal warm-up region. Reuse a fixed set of disjoint slices across competing proposals. A sample win only earns a full test.
3. **Propose.** Start with the unchanged representation, one structural alternative and one context-model variation. Keep the backend unchanged while measuring each representation, then explore combinations. Seed new choices from verified gains. Log why a variant might help. Record whether proposals were human-written, agent-written or parameter mutations.
4. **Validate the inverse before spending CPU.** For arbitrary input transforms require `inverse(forward(x)) == x` over the selected data. Test empty residue lists, boundary rows and literal escapes. Reject any proposal that changes a byte. For approximations, encode every correction needed to reconstruct the original.
5. **Screen and promote.** Deduplicate by input hash, code hash, backend, parameters and sampling configuration. For a full run, time both directions. Rank on net packaged byte savings including metadata, model and decoder cost. Reserve some time for new hypotheses. Stop a family if repeated full evaluations fail or the expected runtime cannot fit.
6. **Integrate.** Rebuild a joint candidate from B and the complete accepted replacement set. Two changes that share a decoder, dictionary or model can conflict. Re-run all affected inverses. Mark a candidate provisional until a clean restore has passed.
7. **Commit.** Only after independent verification, write an immutable archive under its digest. Update `best.json` via a temporary file, flush it and atomically replace the pointer. Keep the previous verified archive. Equal-sized results are ties. Prefer a faster decoder on a tie and document the decision.
8. **Recover.** Use a file lock for a single scheduler. On restart read the original deadline, revalidate the current winner and reconcile unfinished trials. Do not restart jobs solely because a file exists. Preserve failed logs, mark timeouts and discard partial byte counts. On insufficient time return the previous verified winner.

### Practical resource and evaluation rules

- Set workers from CPU affinity, quota, free memory and measured peak memory per job. Start with one candidate. Keep CPU-heavy libraries at one thread per worker. Use fresh temporary directories and cap concurrent compiles.
- For a production scheduler, manage each process tree, collect exit code, elapsed time and peak memory, and terminate descendants on cancellation. Ensure nested workers cannot escape the clock. Stop scheduling before final verification time. Do not assume summing per-process RSS equals the host peak.
- Use data already present inside the target file, or pay for necessary data in the archive. No hidden caches, corpus downloads, test-file lookups, unrelated files, environment secrets, outside pretrained weights or free fitted coefficients at decode. Original hash values are for verification.
- For rigorous evaluation put the decoder in a fresh no-network container with a minimal read-only runtime, empty writable scratch area, no corpus mount and no credentials. Enforce output size and execution limits. Verify bytes in a separate trusted parent. If the environment does not support this, describe the exact checks you did and call the result local.
- The working tools execute reviewed code and run checks. They do not automatically enforce the paper's runtime, 32 GB process cap or filesystem isolation. The future controller should classify malformed output, memory exhaustion and wrong hashes separately.

### Minimum persistent records

Store `session.json`, a machine description, `trials.jsonl`, `best.json`, per-trial logs and immutable archives. A trial row should capture the following information. This schema uses nulls for measurements that do not exist yet.

```json
{
  "id": "moz-operands-001",
  "parent": "B",
  "file": "mozilla",
  "stream": "compact",
  "hypothesis": "Separate operand classes before the existing binary model",
  "source_sha256": null,
  "input_sha256": null,
  "method": "binary",
  "sample_ranges": [],
  "command": [],
  "started_utc": null,
  "elapsed_s": null,
  "peak_rss_kib": null,
  "payload_bytes": null,
  "decoder_and_side_bytes": null,
  "complete_archive_bytes": null,
  "delta_vs_parent_bytes": null,
  "stream_roundtrip": null,
  "verified_original_count": 0,
  "archive_sha256": null,
  "status": "planned",
  "reason": null
}
```

A negative delta is smaller. A failed or timed-out trial has no valid score. Reserve `verified_winner` for a complete archive that passed all twelve checks. Keep paths relative to the project so the run can move across machines. Exclude environment dumps and tokens from logs.

## 9. Troubleshooting

| Symptom | Action |
|---|---|
| Studio access fails | Preserve the work locally. Do not create duplicate instances, touch unrelated projects, request credentials or claim remote execution. |
| B CRC or digest mismatch | Restore the exact original seed. Never update the reference pins to fit a damaged archive. |
| `FileExistsError` | Use a fresh recovery or trial directory. If the error is from clock initialization, read `window.py status` instead. |
| Mozilla or Samba fails during recompression | Compare zlib runtime, raw Deflate versus wrapped zlib, levels, lengths, entry order and GIF clear positions. Preserve exact originals as fallback data inside a new archive when needed. |
| Different text or image results | Check CRLF, binary mode, little-endian coefficients, grouping thresholds and compiler flags. Check `.par` and `.ac` as a pair. Avoid fast-math. |
| Memory error, killed process, exit 137 | Preserve the error, inspect memory evidence, lower worker count or model size. Exit 137 alone does not prove an out-of-memory kill. Do not score fragments. |
| Timeout 124 or incomplete log | Mark the run incomplete and account for its time. Keep the prior verified candidate. |
| A trial improves but the final ZIP grows | Check added source, duplicate obsolete payloads, side files and the outer compression layer. Inspect the ZIP member list. |
| Differences of only a few bytes | Repeat with controlled metadata and the same decoder. Separate archive timestamp effects from algorithmic savings. |
| Only the archive is available | Use the archive-only recovery commands in Section 2. The raw corpus and the historical build workspace are unnecessary for restoring B. |

## 10. What was tested for this handoff

- Compared all 12 previously recovered files byte for byte against the independently downloaded Silesia ZIP, then checked all lengths and SHA-256 values against the paper.
- The original B recovery used Python 3.12.16 with zlib 1.4. A second clean restore through `check.py` succeeded with Python 3.13.5, zlib 1.3.1, GNU C++ 14.2.0 and four workers on x86-64 Linux. Both used the identical B ZIP. These observations do not guarantee identical Deflate output on all systems.
- Regenerated all 11 input streams and checked them against `streams.json`. Reproduced the side files, SAO payloads, image payloads using stored coefficients and the generated OSDB original. Rechecked the native image and SAO inverses. This does not claim an end-to-end byte-identical rerun of every inner ZPAQ encoding.
- Compiled the bundled ZPAQ, ran a full XML control encode and decode, tested both the no-change repack and a replacement, and tested the clock's immediate run, timeout, reserve rejection and refusal to reinitialize. The XML control was not promoted.
- No new optimization campaign, GPU run, paid instance, public release, sandbox audit or official benchmark submission was performed in preparing this package.

### Kit contents and provenance

| Path | Use |
|---|---|
| `Silesia_Handoff.md` | This complete briefing |
| `Silesia_B.zip` | Frozen winner, decoder, source, coefficients, layout and license |
| `KIT.sha256` and `ORIGINALS.sha256` | Transfer checks and independent output reference |
| `check.py`, `window.py` | Trusted local recovery checks and command clock |
| `streams.py`, `regenerate.py`, `repack.py`, `diagnose.py` | Single-method trial, forward transforms, packaging and structural inspection |
| `per_file.csv`, `members.csv`, `streams.json`, `methods.json` | Exact scores, member inventory, stream pins and custom settings |
| `evidence/` | Local and external codec CSVs, entropy table, saved logs, structure inventory, control run and verification report |
| `reference/` | Historical fitting and exploratory sources. Read before adapting. Some use old relative paths, optional NumPy, or scratch filenames. They are not entry points for the kit. |

Earlier archives remain useful for historical comparison. They are not needed to run this kit. The original filenames and SHA-256 fingerprints are below.

```text
1a95fcfff695c5a90cebc653a925e994b3fce9c24f0e409025a242103793d3a0  Silesia_hybrid.zip
c76b2986a16e52194f0f2c33117a4cc9f075752a3b9c9b4a599b7a280b68f049  Silesia_A.zip
8c545ccf330201e6c349d80aabe296f0a3eb78f391ba3b98eeddf6d0d9f20477  Silesia_B.zip
bdc6251ff58509e42f60f661c35d6111afb5919a382b18eea814187a914469d2  Shannon_test.zip
```

### Original SHA-256 manifest

These are the contents of `ORIGINALS.sha256`. Copy them into an independent verification environment if only this document is available.

```text
b24c37886142e11d0ee687db6ab06f936207aa7f2ea1fd1d9a36763c7a507e6a  dickens
657fc3764b0c75ac9de9623125705831ebbfbe08fed248df73bc2dc66e2a963b  mozilla
68637ed52e3e4860174ed2dc0840ac77d5f1a60abbcb13770d5754e3774d53e6  mr
fc63a31770947b8c2062d3b19ca94c00485a232bb91b502021948fee983e1635  nci
e7ee013880d34dd5208283d0d3d91b07f442e067454276095ded14f322a656eb  ooffice
60f027179302ca3ad87c58ac90b6be72ec23588aaa7a3b7fe8ecc0f11def3fa3  osdb
0eac0114a3dfe6e2ee1f345a0f79d653cb26c3bc9f0ed79238af4933422b7578  reymont
93ba07bc44d8267789c1d911992f40b089ffa2140b4a160fac11ccae9a40e7b2  samba
c2d0ea2cc59d4c21b7fe43a71499342a00cbe530a1d5548770e91ecd6214adcc  sao
6a68f69b26daf09f9dd84f7470368553194a0b294fcfa80f1604efb11143a383  webster
7de9fce1405dc44ae5e6813ed21cd5751e761bd4265655a005d39b9685d1c9ad  x-ray
0e82e54e695c1938e4193448022543845b33020c8be6bf3bf3ead2224903e08c  xml
```

### Final report to send back

Lead with **the smallest verified whole-archive byte count, the change from B and whether it beat 21,891,409 bytes**. Then state the comparison track and whether all 12 files passed. Include the winning ZIP and checksum, code or patch to reproduce it, trial ledger, elapsed wall time, CPU and memory observations, decoder time, failed attempts, and the highest-value untested idea. Explicitly state whether the new Studio was stopped. If no candidate qualifies, return B and distinguish the best unverified idea from the verified result.

