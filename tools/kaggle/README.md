# Kaggle runner

Runs one experiment on a Kaggle GPU (or CPU) session and fetches its results.

```
python tools/kaggle/kg.py go 001-name -m "what changed"   # upload repo, wait, start the run
python tools/kaggle/kg.py status 001-name
python tools/kaggle/kg.py pull 001-name                   # results in runs/001-name/out/
```

`go` is `dataset` followed by `run`; each can be used alone. Add `--gpu none` for a CPU session,
`--gpu p100` for a P100, `--timeout SECONDS` to cap the run, and `--dry-run` to build the upload
folders in `tools/kaggle/.build/` without sending anything.

## How it works

1. `dataset` packs the **committed** repository (`git archive HEAD`) into `repo.tar.gz`, with the
   commit hash in `COMMIT`, and uploads it as a new version of your private dataset
   `banwaithutter`. Uncommitted changes are not uploaded: commit first. Files not in git (binaries,
   weights) can be added with `--extra DIR`; the notebook sees them in `/tmp/repo/extra/`.
2. `run` copies `runner.ipynb`, writes the experiment name into it, and pushes it as a private
   notebook named `bh-<experiment>` with the dataset attached. Each experiment has its own
   notebook, so two can run at the same time.
3. The notebook extracts the repository to `/tmp/repo`, gets enwik9 into `/tmp/data/` (from an
   attached dataset if one has it, otherwise from mattmahoney.net, checked by SHA-1), installs
   `requirements.txt` from the experiment folder if there is one, runs `run.py`, and runs
   `tools/check.py` if there is a `codec.py`.
4. Everything written to `/kaggle/working/out/` is saved. `summary.json` there records the commit,
   CPU, GPU, RAM, exit codes and run times.

## What an experiment needs for Kaggle

`experiments/NNN-name/run.py`, run from its own folder as:

```
python run.py --data /tmp/data --out /kaggle/working/out
```

Read enwik9 from `--data`, and write results (bits/byte, sizes, weights, logs) to `--out`.
Optional: `requirements.txt` in the same folder.

## Limits

Kaggle's own quotas apply: at most 2 GPU sessions, 10 CPU sessions and 1 TPU session at a time,
plus the weekly GPU hours. Your Kaggle username is read from your CLI login and never written
into the repository. Keep `kaggle.json` out of git.
