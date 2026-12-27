# Prize rules and standings

Checked 2026-12-27. Re-check before relying on any of it.

## Rules

Source: [rules](https://hutter1.net/prize/hrules.htm) unless noted.

- **Main form:** `comp9.exe` takes enwik9 and writes `archive9.exe`, which rebuilds it with no input. S = size(comp9.exe or its zip) + size(archive9.exe).
- **Alternative form:** `comp9a.exe` writes `archive9.bhm`; `decomp9.exe` rebuilds from it. S = size(comp9a) + 2 x size(decomp9) + size(archive9.bhm). The 2 becomes 1 if both programs are the same file.
- Zipped source with a makefile may replace an executable. Needed command-line options add their length to S.
- **Limits, for each program:** under 70,000/T hours, where T is the test machine's Geekbench 5 score; at most 10 GB RAM and 100 GB disk; no GPU. The [prize page](https://www.hutter1.net/prize/index.htm) says a single CPU core and about 50 hours.
- **Award:** 500,000 euros x (L - S) / L, where L is the previous record. Minimum 1%.
- Windows or Linux x86 executables that need no extra installation or outside input.
- Documented source must be public under an OSI-approved licence before payment.
- At least 30 days of public comment. Submissions are handled in order.

What the submission email must contain is in [../submission/WRITEUP.md](../submission/WRITEUP.md).

## Standings

- Last awarded record: 100,424,672 bytes, Vladimir Ivanov, 24 July 2026 ([prize page](https://www.hutter1.net/prize/index.htm)). The rules page still says about 116 MB, which is out of date.
- From the user's brief, **not re-checked by an agent** ([benchmark page](https://mattmahoney.net/dc/text.html)):
  - Pending: cmix-neif 2.0 at 93,388,956; brainfreeze 1.0 at 92,377,889; cmix-ma77e at 92,310,902.
  - cmix-harbor 1.0 at 91,706,706, but with about 16.5 GB RAM, which is over the limit.
  - Working target: about 91 MB, and moving.
