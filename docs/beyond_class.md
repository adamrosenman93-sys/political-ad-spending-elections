# Methods and tools beyond class

| Method / tool | Why it was needed | Where it is used |
|---|---|---|
| python-dotenv (listed for Phase 1 in CLAUDE.md) | Reads the FEC API key from `.env` so it is not in the code | `src/collect/collect_openfec.py` |

PostgreSQL was part of the original plan but was dropped (2026-11-29): the raw files load fine
with pandas, which the course teaches.
