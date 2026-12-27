# State

Updated: 2026-12-27

## Now

Repository set up. No experiments yet.

## Next

1. User answers open question 1 from first principles. **Ask it, do not explain it.**
2. User writes a next-byte predictor with an arithmetic coder in Python, for a 1 MB slice.
3. Compare it with gzip and xz on the same slice and confirm exact decompression (`tools/check.py --input`).
4. Read the FAQ, the rules and the fx2-cmix source.
5. Choose one idea and commit its predicted gain in bytes before running it.
6. Continue or stop based on that result.

## Open questions

1. If a model gives the correct next letter a 50% chance, how many bits should storing it cost? At 25%? What is the general rule, and why? (asked, not answered)
2. Can a memory mechanism save more bytes than its own code and weights cost?
3. Which part of enwik9 costs the most bits today?
4. What is the theoretical floor, and how far is 91 MB from it?

## Remind the user at submission

They asked for this on 2026-12-27. When submission comes up, go through these with them:

- One line that runs the archive
- Program names, versions and options
- Sizes of the compressor and the archive
- Run time, peak RAM and disk used
- The test machine, with its Geekbench 5 score
- How to compile and use it

The full list, including links, licence and algorithm document, is in [WRITEUP.md](../submission/WRITEUP.md).

## Undecided

- Licence. It must be OSI-approved. fx2-cmix is GPL-3.0, so reusing its code points to GPL-3.0.
