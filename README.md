# BitLoom

How small can a lossless archive get when it has to carry its own decoder?

BitLoom measures the finished ZIP against all 211,938,580 bytes of the [Silesia corpus](https://sun.aei.polsl.pl/~sdeor/index.php?page=silesia). Each candidate has to recover all 12 files with the expected SHA-256 hashes.

## Results

**[OSDB follow-up](osdb/)** — A separate 581-byte archive restores 10,085,684 bytes. This saves three bytes over the published 584-byte example by optimizing the Appendix H generator and its runner. The original full-corpus measurements below are unchanged.

**[BitLoom E](BitLoom-E.zip) is 27,353,513 bytes**, a reduction of 1,300,590 bytes (4.54%) from B. Its 1.03251 bits per original byte include the complete ZIP, decoder sources, model parameters, side data and metadata. The [paper](https://arxiv.org/abs/2612.43157) reports 21,891,409 bytes. E would need to save another 5,462,105 bytes to beat that number.

| Measurement | Counted bytes | Verification |
| --- | ---: | --- |
| B, shared ZIP | 28,654,103 | 12/12 |
| C, extraction driver | 28,553,720 | 12/12 |
| D, first hybrid | 27,518,813 | [12/12](results/D.verified.json) |
| E, shared ZIP | 27,353,513 | [12/12](results/BitLoom-E.verified.json) |
| E, independent files | 27,614,821 | [12/12](results/standalone.verified.json) |

The shared restore took 528.91 seconds locally with three workers including compilation. Peak sampled process-tree RSS was 3,393,676 KiB, approximately 3.24 GiB. Shared pages can be counted more than once. The [Lightning run](results/lightning.md) used a separate four-CPU machine.

The independent total counts twelve complete `.kolm` files, including a 50-byte header, UTF-8 decoder and payload for each. No shared decoder discount applies. Each file ran alone with no corpus or network access. Prior successes were reused only for byte-identical archives. The search used prior work, local CPU time and Lightning CPU time with a different compiler environment and budget from the paper. These measurements support a size comparison only.


## Download and verify E

Use x86-64 Linux with Python 3.10+, GNU gcc and g++, zlib, lzma, Bubblewrap and working unprivileged user namespaces. [BitLoom.ipynb](BitLoom.ipynb) provides an interactive run. For a direct download, start in an empty directory.

```sh
base=https://raw.githubusercontent.com/Sanjidh090/BitLoom/cc95d14fcf33db5dd81f06c31a186c4aeb86fe57
wget "$base/Silesia_Resume_Kit.zip" "$base/BitLoom-E.zip" "$base/verify.py" "$base/standalone.py"
echo '3a8dedbeef34aa0b1b5d1a959da2532aeb6dc2fff7fc99d107e54cae24e760d6  Silesia_Resume_Kit.zip' | sha256sum -c -
echo '5f99bc67f6f3c5419cce0a1744e8d4d9fbc22b8092abe2b4c5684f7606b184ec  BitLoom-E.zip' | sha256sum -c -
python3 -m zipfile -e Silesia_Resume_Kit.zip lab
cd lab
sha256sum -c KIT.sha256
cp ../verify.py ../standalone.py .
python3 verify.py ../BitLoom-E.zip 3
# Optional independent builds and checks, two workers
python3 standalone.py ../BitLoom-E.zip separate 2
```

The parent checks recovered bytes against the kit's external manifest. Each child runs offline in a fresh namespace with the compiler and system runtime available. Use a fresh output directory to rerun all standalone checks. A resume skips an artifact only when its SHA-256 matches a prior success. Never use Python's `-O` flag here because it disables assertions.

## How E works

* Mozilla uses a context mixer on reversed instruction words and dynamic data. A bundled, modified [Info-ZIP deflater](deflater/NOTICE) reproduces 28 additional JAR records exactly, so the archive can store their expanded contents in a more compressible form.
* OOffice reconstructs relocation entries from pointer patterns plus exceptions. Samba reorganizes code tables before mixing. XML and NCI use the mixer too.
* Four streams use tuned ZPAQ contexts. An extraction driver handles the retained data and index blocks. The image predictor tests selected modes 18 for MR and 34 for X-ray.

[Byte accounting](results/bytes.csv) assigns compressed member sizes using the kit's file map. Remaining members and ZIP framing are charged separately. [Lightning trials](results/lightning.txt) were transcribed from the notebook. Sample and full-stream values exclude shared costs. Per-process RSS can retain earlier high-water marks. [Local trials](results/trials.jsonl) and the other [logs](results/) cover replay and screening.

The mixer lost to tuned ZPAQ on Webster, Dickens, PDF and icons. A larger mixer produced mixed sample results. A PAQ8PX speed pilot stopped before completing a file and has no score. Mozilla still accounts for the largest independent gap. A promising untested approach is to separate the Alpha instruction fields and predict branch targets relative to nearby functions, then measure the residuals and inverse code together.

The optional rebuild uses [recipe.json](recipe.json) and the pinned B streams. Reassembly from cached streams was tested. A clean end-to-end notebook rebuild has yet to be timed. Exact container bytes can depend on compiler, Python, zlib and liblzma versions. The reference build used Python 3.14.4 and zlib 1.3.1.


## Reproduce the baseline

On x86-64 Linux with Python 3.10+, zlib, lzma and GNU C++17, use a fresh directory.

```sh
echo '3a8dedbeef34aa0b1b5d1a959da2532aeb6dc2fff7fc99d107e54cae24e760d6  Silesia_Resume_Kit.zip' | sha256sum -c -
python3 -m zipfile -e Silesia_Resume_Kit.zip lab
cp pack.py lab/
cd lab
sha256sum -c KIT.sha256
python3 check.py --work baseline --jobs 2
python3 pack.py
python3 check.py --archive C.zip --work verify-C --jobs 2
```

The transfer kit includes the 28,654,103-byte baseline B, evidence and source code. Pass C replaces the full archiver with a small extraction driver and keeps only the data and index blocks. Run reviewed decoders in an isolated environment. The supplied check script verifies content but does not enforce isolation.

The [handoff](Silesia_Handoff.md) records prior results and the 21,891,409-byte reference from [Data Compression via Coding Agents](https://arxiv.org/abs/2612.43157). The reference sums independent archives. BitLoom shares decoder code across files, so totals are a size comparison only.

The kit retains the ZPAQ notices in [COPYING](COPYING). The OSDB generator is adapted from Appendix H of the referenced work. The original benchmark materials remain subject to their respective terms. Treat executable samples as inert data.

>> This repo is developed by an AI agent entirely with my permission </Sanjidh090>. The idea was why we need a coding agent for data compression. Turned out coding agents sometimes figure out if there is a hidden pattern and this way modern compression techniques comes nowhere near this. The author ot the paper </Yaniv Leviathan> <https://arxiv.org/pdf/2612.43157> <Data Compression via Coding Agents> is a legend in AI world so it's a trustworthy claim though my agents have not been able to reach the paper described compression level.I am using GPT 6.3 Astra
