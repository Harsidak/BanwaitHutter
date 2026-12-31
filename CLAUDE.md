# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

An attempt at the Hutter Prize: compress enwik9 (1,000,000,000 bytes) losslessly within the time and memory limits. The first goal is to find out, with cheap experiments, whether there is an idea worth entering. Constraints and sources are in `.agents/RULES.md`.

## Start and end of every session

1. Read `.agents/INDEX.md`, then `.agents/STATE.md`.
2. Before stopping, update `STATE.md` (rewrite it, it is only the present) and add an entry to `.agents/JOURNAL.md` (append only).

When submission comes up, remind the user of the submission list in `STATE.md`. They asked for this.

This repository is public. Do not put personal details, hardware, accounts or credentials in it.

## Working agreement

- The user writes the compressor and experiment code. Say what to change and where, then review it. Do not write it for them. Repository tooling, CI and notes are fine to write.
- Ask the user to predict before explaining. Do not reveal answers to questions listed as open in `STATE.md`.
- Give the strongest objection first, then help.
- Use simple technical language, no story analogies.
- Separate fact, contested claim and opinion. Cite sources. Never invent numbers.
- Do not set deadlines.

## Commands

```
python tools/check.py                                  # round-trip every experiment on small built-in inputs
python tools/check.py experiments/001-name             # one experiment
python tools/check.py experiments/001-name --input data/slice.bin   # on a real slice, compared with gzip and xz
```

```
python tools/kaggle/kg.py go 001-name -m "note"         # upload committed repo to Kaggle, run experiments/001-name/run.py there
python tools/kaggle/kg.py pull 001-name                 # fetch its output to runs/001-name/
```

CI runs the first command on every push. Pushing a `v*` tag runs it again and publishes a GitHub release.

## Conventions

- An experiment is `experiments/NNN-name/`, copied from `experiments/_template/`. Its predicted gain in bytes is committed **before** it is run. Every experiment gets a row in `experiments/LOG.md`, including failures.
- A codec is `codec.py` in the experiment folder, run as `codec.py c IN OUT` and `codec.py d IN OUT`. `d` must rebuild the input using only the compressed file. `tools/check.py` finds experiments by this file.
- Count everything the decoder needs (code, weights, dictionaries), not only the compressed output.
- `data/` is git-ignored. Never commit enwik9 or slices of it.
- Files are compared byte for byte, so always open them in binary mode.
