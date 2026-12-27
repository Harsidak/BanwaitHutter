# BanwaitHutter

Work towards the [Hutter Prize](https://www.hutter1.net/prize/index.htm): compress enwik9, 1 GB of English Wikipedia, as small as possible and rebuild it exactly.

**Status:** setup. No experiments have been run and there is no result yet.

## Layout

| Path | Contents |
|---|---|
| `experiments/` | One folder per idea, plus [LOG.md](experiments/LOG.md) with every prediction and result |
| `submission/` | [WRITEUP.md](submission/WRITEUP.md), the draft blog post and prize write-up |
| `tools/` | `check.py`, which confirms each codec is lossless and compares it with gzip and xz |
| `.agents/` | Working memory for AI agents: current state, journal, prize rules |
| `data/` | Local only, not committed |

## Setup

Python 3 is the only requirement so far.

1. Download [enwik9.zip](https://mattmahoney.net/dc/enwik9.zip) (322,592,222 bytes) and extract `enwik9` into `data/`.
2. Check it: 1,000,000,000 bytes, SHA-1 `2996e86fb978f93cca8f566cc56998923e7fe581` ([source](https://mattmahoney.net/dc/textdata.html)).

   ```
   sha1sum data/enwik9                          # Linux
   Get-FileHash data/enwik9 -Algorithm SHA1     # PowerShell
   ```
3. Cut a 1 MB slice for quick experiments:

   ```
   python -c "open('data/slice.bin','wb').write(open('data/enwik9','rb').read(1000000))"
   ```

## Run an experiment

```
python tools/check.py experiments/001-name --input data/slice.bin
```

To add one, see [experiments/README.md](experiments/README.md).

## Releases

Pushing a tag such as `v0.1.0` runs the checks and publishes a [release](https://github.com/Harsidak/BanwaitHutter/releases) with the source, experiment log, write-up and SHA-256 checksums.

```
git tag v0.1.0
git push origin v0.1.0
```
