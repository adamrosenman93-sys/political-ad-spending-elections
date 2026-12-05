# Methods and tools beyond class

| Method / tool | Why it was needed | Where it is used |
|---|---|---|
| python-dotenv (listed for Phase 1 in CLAUDE.md) | Reads the FEC API key from `.env` so it is not in the code | `src/collect/collect_openfec.py` |
| `re` (Python standard library, regular expressions) | Splits candidate names into parts so MIT results can be matched to FEC records | `notebooks/main.ipynb`, step 6 (used again in step 7) |

PostgreSQL was part of the original plan but was dropped (2026-11-29): the raw files load fine
with pandas, which the course teaches.
