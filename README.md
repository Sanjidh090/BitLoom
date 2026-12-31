# BitLoom

How small can a lossless archive get when it has to carry its own decoder?

BitLoom measures the finished ZIP against all 211,938,580 bytes of the [Silesia corpus](https://sun.aei.polsl.pl/~sdeor/index.php?page=silesia). Each candidate has to recover all 12 files with the expected SHA-256 hashes.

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
