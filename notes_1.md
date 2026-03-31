<p align="center">
  <strong>Self-learning notes</strong><br>
  <sub>Theory · Snippets · Mini-project · Cursor prompt</sub>
</p>

# Data Engineering — Revision & Practice

> **Purpose.** Pair **theory** (what/why) with **implementation** (how). Read here, run code locally, then build the modular pipeline when you are ready.

---

## Table of contents

| Section | Topics |
|--------|--------|
| [How to use](#how-to-use-this-doc) | Order of study, checkpoint |
| [Part A: Theory](#part-a-theory) | Role of DE, skills, pipeline, OLTP/OLAP, warehouse vs lake |
| [Notebook vs `.py`](#notebook-vs-py) | Where exploration ends and pipelines begin |
| [Part B: Implementation](#part-b-implementation) | Python, SQL, Spark snippets |
| [Part C: Mini project](#part-c-mini-project) | Stretch goals |
| [Part D: Cursor prompt](#part-d-cursor-prompt) | Collapsible — paste into Cursor |
| [Closing takeaway](#closing-takeaway) | One-sentence summary |

---

## How to use this doc

1. Read **[Part A](#part-a-theory)** in order — it builds a single mental model.
2. Run **[Part B](#part-b-implementation)** in a virtualenv:
   ```bash
   python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
   pip install requests pandas pyyaml
   # Optional: pip install pyspark jupyter
   ```
   Treat **`src/*.py`** as the main practice surface; use **at most one** notebook under something like `exploration/` (see [Notebook vs `.py`](#notebook-vs-py)).
3. Build the **[mini project](#part-c-mini-project)** or paste the **[Cursor prompt](#part-d-cursor-prompt)** to scaffold a repo.
4. **Checkpoint.** Sketch the pipeline end-to-end and name **one credible failure mode** per stage. If you can do that without the doc, the basics have stuck.

---

## Part A: Theory

### A1. What data engineering is

**Definition.** Design and operate **systems that move data** from sources through **ingestion → storage → processing → serving**, so analytics, ML, and products consume **reliable, timely, usable** data.

**What “good” looks like**

| Goal | Meaning |
|------|---------|
| **Correctness** | Data matches reality within agreed rules (validation, reconciliation). |
| **Reliability** | Retries, idempotency where needed; failures visible via logs and metrics. |
| **Scalability** | Batch and/or streaming patterns matched to volume and latency. |
| **Governance** | Lineage, access, retention — even small projects benefit from documented assumptions. |

> **Memory hook.** *Data engineering = moving data reliably from source to a usable shape at the right scale.*

---

### A2. Why it matters

- ML and BI need **consistent inputs**; brittle pipelines create silent wrong answers.
- Production data is **late, duplicated, and schema-drifting**; engineering is how you absorb that.

Data engineers provide the **plumbing and platform** under analytics and ML — not “only scripts.”

---

### A3. Core skills (practical prioritisation)

| Area | Focus |
|------|--------|
| **Python** | Scripts, modules, typing, small tests, a runnable CLI or job entrypoint. |
| **SQL** | Joins, aggregates, filters, **window functions**, high-level intuition for cost. |
| **Data modelling** | Star schema, keys, SCDs — conceptually first. |
| **Distributed stack** | HDFS / Hive / Spark at **when-to-use** depth; deepen on the job. |

**Optional:** Java or Scala where Spark on the JVM is standard — not required to start.

---

### A4. Types of data

| Type | Examples | Typical stores / patterns |
|------|----------|---------------------------|
| **Structured** | Tables | PostgreSQL, warehouse tables |
| **Semi-structured** | JSON, messy CSV | Object storage, document DBs |
| **Unstructured** | Logs, images, PDFs | Data lake + parsers / ML |

> **Practice link.** Semi-structured sources often need **schema-on-read** (infer or enforce in code).

---

### A5. Big data — three Vs (+ veracity)

| V | Meaning |
|---|---------|
| **Volume** | Too large for one machine for *your* workload. |
| **Velocity** | Batch vs near-real-time vs streaming. |
| **Variety** | Many sources and formats. |
| **Veracity** | Trust: nulls, duplicates, biased or broken sensors. |

Spark and Hadoop help when **volume or transform complexity** pushes you off a single box. Many problems are still **SQL + Python + a warehouse** until scale forces more machinery.

---

### A6. The pipeline (mental model)

```text
Source → Ingest → (raw) storage → Transform → (curated) storage → Serve
```

| Stage | Idea | Failure modes (examples) |
|-------|------|---------------------------|
| **Ingest** | Pull (API, DB) or push (streams). Auth, rate limits, retries. | Timeouts, partial fetch, upstream schema change. |
| **Storage** | Landing vs curated layers. | No partitioning → slow scans; no retention → cost and clutter. |
| **Transform** | Clean, join, dedupe. **ETL** (transform before load) vs **ELT** (load then transform in warehouse). | Double runs, non-idempotent writes. |
| **Serve** | BI, reverse ETL, feature stores. | Stale snapshots, wrong grain (row vs daily roll-up). |

**ETL vs ELT (short).** ETL shapes data before it lands in the warehouse. ELT loads a raw-ish layer first, then transforms in SQL or the warehouse engine. Many teams prefer **ELT** for flexibility today.

---

### A7. OLTP vs OLAP

| | **OLTP** | **OLAP** |
|--|----------|----------|
| **Workload** | Many small transactional reads/writes | Heavy scans and aggregates |
| **Examples** | App databases (MySQL, Postgres OLTP-style) | Snowflake, BigQuery, Redshift, … |
| **Shape** | Often more normalised | Often denormalised / star / columnar |

Avoid **heavy reporting** straight on a busy OLTP primary when you can use a replica or warehouse.

---

### A8. Warehouse vs data lake

| | **Warehouse** | **Lake** |
|--|---------------|----------|
| **Content** | Curated, modelled tables | Raw + processed files |
| **Schema** | Stricter by convention | Flexible at ingest — discipline required |
| **Users** | Analysts, semantic layers | Engineers, ML, exploration |

**Lakehouse** blends files + SQL + governance; expect to hear this term in modern stacks.

---

### A9. Production habits (even in learning projects)

- **Configuration** — URLs, paths, batch sizes in **config or env**, not magic strings in code.
- **Logging** — level + stage + message; correlation IDs when you go distributed.
- **Validation** — row counts, required columns, key uniqueness, simple business rules.
- **Errors** — handle at I/O boundaries; **never** bare `except:` that hides stack traces.

---

## Notebook vs `.py`

| | **Jupyter (`.ipynb`)** | **`src/*.py` project** |
|--|------------------------|------------------------|
| **Best for** | Step-by-step API/schema exploration, quick plots | Modular ETL, logging, config, cron, tests |
| **Role** | Scratch / learning lane | **Canonical** implementation for this track |

> **Rule.** This file holds **theory and reference snippets**. Your **runnable pipeline** lives in `src/`, `config/`, `data/`, `logs/`. Optional: `exploration/01_api_playground.ipynb` — do **not** replace the full mini project with notebook-only code.

---

## Part B: Implementation

### B1. Ingestion — HTTP API to JSON

```python
import os
import requests

url = os.environ.get("DATA_API_URL", "https://jsonplaceholder.typicode.com/posts")
response = requests.get(url, timeout=30)
response.raise_for_status()
data = response.json()
print(type(data), len(data) if hasattr(data, "__len__") else "n/a")
```

---

### B2. Persist raw JSON (atomic single-file write)

```python
import json
from pathlib import Path

out = Path("data/raw/posts.json")
out.parent.mkdir(parents=True, exist_ok=True)
tmp = out.with_suffix(out.suffix + ".tmp")
with tmp.open("w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
tmp.replace(out)
```

---

### B3. Pandas — load, clean, derived column

```python
import pandas as pd

df = pd.read_json("data/raw/posts.json")

if not df.empty:
    df = df.dropna(subset=["id"])
    df["title_len"] = df["title"].str.len()

print(df.head())
```

---

### B4. SQL — aggregates and windows

**Repeat customers**

```sql
SELECT user_id, COUNT(*) AS order_count
FROM orders
GROUP BY user_id
HAVING COUNT(*) > 5;
```

**Running total per user**

```sql
SELECT
  user_id,
  order_date,
  amount,
  SUM(amount) OVER (
    PARTITION BY user_id
    ORDER BY order_date
    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
  ) AS running_total
FROM orders;
```

---

### B5. Modular ETL (extract / transform / load)

```python
from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import requests


def extract(url: str) -> list[dict]:
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    payload = r.json()
    if not isinstance(payload, list):
        raise ValueError("Expected a JSON array from API")
    return payload


def transform(rows: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(rows)
    if "id" in df.columns:
        df = df.dropna(subset=["id"]).drop_duplicates(subset=["id"])
    return df


def load(df: pd.DataFrame, csv_path: Path) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(csv_path, index=False)


if __name__ == "__main__":
    api = os.environ.get("DATA_API_URL", "https://jsonplaceholder.typicode.com/posts")
    raw = extract(api)
    clean = transform(raw)
    load(clean, Path("data/processed/posts_clean.csv"))
```

---

### B6. Logging and error boundary

```python
import logging
from pathlib import Path


def setup_logging(log_dir: Path) -> None:
    log_dir.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[
            logging.FileHandler(log_dir / "pipeline.log", encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def run_safe() -> None:
    log = logging.getLogger("pipeline")
    try:
        setup_logging(Path("logs"))
        # call extract / transform / load here
        log.info("Pipeline finished OK")
    except Exception:
        log.exception("Pipeline failed")
        raise
```

---

### B7. PySpark — read JSON (local learning)

```python
from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("DataEngIntro").getOrCreate()

df = spark.read.json("data/raw/posts.json")
df_clean = df.dropna(how="all")
df_clean.show(5, truncate=False)

spark.stop()
```

*Small files → Pandas is simpler. Use Spark to learn APIs and distributed execution.*

---

### B8. SQLite — CSV to DB and query

```python
import sqlite3
from pathlib import Path

import pandas as pd

db_path = Path("data/processed/analytics.db")
db_path.parent.mkdir(parents=True, exist_ok=True)
con = sqlite3.connect(db_path)
con.execute("DROP TABLE IF EXISTS posts")
df = pd.read_csv("data/processed/posts_clean.csv")
df.to_sql("posts", con, index=False, if_exists="replace")
rows = con.execute(
    "SELECT userId AS user_id, COUNT(*) AS n FROM posts GROUP BY userId ORDER BY n DESC LIMIT 5"
).fetchall()
print(rows)
con.close()
```

---

## Part C: Mini project

**Working title:** User activity pipeline (or substitute public **posts/users** JSON APIs).

```text
HTTP API → raw JSON → Pandas → curated CSV + SQLite → SQL analysis
```

**Stretch goals**

| Stretch | Why |
|---------|-----|
| `config.yaml` + env overrides | Matches real deployments |
| Validation (counts, columns, uniqueness) | Catches silent drift |
| `cron` or `schedule` | Operations mindset |
| Versioned or idempotent output paths | Safer reruns |

---

## Part D: Cursor prompt

Expand the block below and paste into Cursor (or any assistant) to generate a full `src/` layout.

<details>
<summary><strong>Open — Cursor prompt for full ETL repo</strong></summary>

```text
You are a senior data engineer helping a self-learner.

Build a beginner-to-intermediate Python "ETL intro" repo (not a theory dump).

Layout:
- src/extract.py   — fetch from a public JSON API (configurable URL), timeouts, raise on bad status
- src/transform.py — pandas: schema checks, drop nulls on key columns, dedupe, add one derived column
- src/load.py      — write CSV under data/processed/ and upsert/replace into SQLite
- src/pipeline.py  — orchestrate E+T+L, return exit code friendly to cron
- config/config.yaml — URLs, paths, table name; allow env var override for URL
- logs/            — rotating or daily log file via logging module
- sql/analysis.sql — 2–3 analytical queries documented at top

Requirements:
- Type hints and small functions; no giant scripts
- Explicit error handling at I/O boundaries; log exceptions with stack traces where useful
- README: diagram or bullet pipeline flow, how to run, how to configure, sample outputs
- dependencies in requirements.txt (requests, pandas, pyyaml)

Bonus if time:
- Basic validation module (row count > 0, required columns present, optional uniqueness on id)
- schedule library example in README OR a sample crontab line

Keep explanations in README short; prioritize clean code and structure.
```

</details>

---

## Closing takeaway

| Lens | One line |
|------|----------|
| **Theory** | Pipelines are **contracts** between messy reality and trustworthy tables. |
| **Practice** | Start with **HTTP, files, Pandas, SQL**; add Spark and warehouses when **scale or team norms** require them. |

---

<p align="center">
  <sub>File: <code>notes_1.md</code> — revision + runnable snippets for self-study.</sub>
</p>
