from pathlib import Path

INTEGRATION_ROOT = Path(__file__).resolve().parent
ROADMAP_ROOT = INTEGRATION_ROOT.parent

WEEK1_PROJECT = ROADMAP_ROOT / "AI Engineer Week 1 Ecommerce_AI_Analytics"
WEEK2_PROJECT = ROADMAP_ROOT / "AI_Engineer_Week2 - Copy"

SQL_WORKER = INTEGRATION_ROOT / "workers" / "sql_worker.py"
RAG_WORKER = INTEGRATION_ROOT / "workers" / "rag_worker.py"

WORKER_TIMEOUT_SECONDS = 180

for path in (WEEK1_PROJECT, WEEK2_PROJECT):
    if not path.is_dir():
        raise FileNotFoundError(f"Original project not found: {path}")
