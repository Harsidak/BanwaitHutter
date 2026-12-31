# Experiments

1. Copy `_template/` to the next number, such as `001-order0/`.
2. Fill in the idea, the strongest objection and the predicted gain in bytes. Add a row to [LOG.md](LOG.md). **Commit before running.**
3. Write `codec.py` in that folder:

   ```
   python codec.py c IN OUT    # compress
   python codec.py d IN OUT    # decompress, using only IN
   ```

   It must handle any bytes, including an empty file.
4. Run `python tools/check.py experiments/001-order0 --input data/slice.bin` from the repository root.
5. Record the result and decision in both places, including when it failed.

To run on Kaggle (training, GPU work), add `run.py` taking `--data DIR --out DIR`, then
`python tools/kaggle/kg.py go NNN-name -m "note"`. See [tools/kaggle/README.md](../tools/kaggle/README.md).
