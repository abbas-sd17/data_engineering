# Data engineering — self-learning

Notebook-style theory lives in [**notes_1.md**](notes_1.md). This repo also includes a **minimal ETL pipeline** you can run locally.

## Pipeline flow

```text
config.yaml + optional DATA_API_URL
        │
        ▼
   extract ──► raw JSON (data/raw/)
        │
        ▼
  transform ──► pandas (schema, nulls, dedupe, title_len)
        │
        ▼
   validate ──► row count, columns, unique id
        │
        ▼
      load ──► CSV (data/processed/) + SQLite (replace table)
        │
        ▼
   logs/pipeline.log (rotating)
```

| Step | Module | Role |
|------|--------|------|
| Extract | `src/extract.py` | HTTP GET, JSON array, optional raw file |
| Transform | `src/transform.py` | Required columns, `dropna`, dedupe, derived `title_len` |
| Validate | `src/validate.py` | Min rows, column presence, unique `id` |
| Load | `src/load.py` | `to_csv`, `to_sql(..., if_exists="replace")` |
| Orchestrate | `src/pipeline.py` | Config, rotating logs, exit `0` / `1` |

## Quick start

```bash
git clone https://github.com/abbas-sd17/data_engineering.git
cd data_engineering
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python3 -m src.pipeline     # run from repo root
echo $?                    # expect 0 on success (Unix)
```

**Configure**

- Defaults live in [**config/config.yaml**](config/config.yaml) (`api.url`, paths, SQLite table, logging rotation).
- **Override API URL:** `export DATA_API_URL="https://jsonplaceholder.typicode.com/posts"` (or any other JSON array endpoint matching the same shape).

**Analyse SQLite**

```bash
sqlite3 data/processed/analytics.db < sql/analysis.sql
```

Or open `sql/analysis.sql` and run statements in your SQL client.

## Sample outputs (successful run)

- **CSV:** `data/processed/posts_clean.csv` — columns include `id`, `userId`, `title`, `body`, `title_len`.
- **SQLite:** table `posts` in `data/processed/analytics.db` (full refresh each run).
- **Logs:** `logs/pipeline.log` (rotates by size; see `logging` in config).

```bash
head -n 3 data/processed/posts_clean.csv
sqlite3 data/processed/analytics.db "SELECT COUNT(*) AS n FROM posts;"
```

## Scheduling

**cron (daily 06:30, user profile — adjust paths):**

```cron
30 6 * * * cd /path/to/data_engineering && /path/to/.venv/bin/python3 -m src.pipeline >> /path/to/data_engineering/logs/cron.log 2>&1
```

**Python `schedule` (illustrative; run in a long-lived process or systemd):**

```python
import schedule
import time
import subprocess
import sys

def job():
    subprocess.run([sys.executable, "-m", "src.pipeline"], cwd="/path/to/data_engineering", check=False)

schedule.every().day.at("06:30").do(job)
while True:
    schedule.run_pending()
    time.sleep(60)
```

(`schedule` is listed in `requirements.txt` for experiments; production jobs often use cron, Airflow, or a cloud scheduler.)

## macOS SSL note

If `requests` fails with `SSL: CERTIFICATE_VERIFY_FAILED` when calling HTTPS APIs, install certs for your Python (e.g. run **Install Certificates.command** next to the `python3` binary, or use a venv created after fixing certs). The pipeline itself does not disable TLS verification.

## Repository layout

```text
config/config.yaml
data/raw/          # raw JSON from extract
data/processed/    # CSV + SQLite
logs/              # rotating pipeline.log
sql/analysis.sql
src/
  config_loader.py
  extract.py
  transform.py
  validate.py
  load.py
  pipeline.py
notes_1.md
requirements.txt
```

Remote: [github.com/abbas-sd17/data_engineering](https://github.com/abbas-sd17/data_engineering)

---

*Self-learning track.*
