# Methods and tools beyond class

| Method / tool | Why it was needed | Where it is used |
|---|---|---|
| PostgreSQL (approved in the project proposal) | Stores the large raw files (FEC operating expenditures have about 2 million rows per cycle) in staging tables | `src/load_staging.py` |
| psycopg2 (Python PostgreSQL driver, listed for Phase 1 in CLAUDE.md) | Lets Python run `COPY` to load files into PostgreSQL | `src/load_staging.py` |
| python-dotenv (listed for Phase 1 in CLAUDE.md) | Reads the FEC API key and database password from `.env` so they are not in the code | `src/collect/collect_openfec.py`, `src/load_staging.py` |
