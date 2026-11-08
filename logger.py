import json, uuid
from datetime import datetime, timezone
from pathlib import Path

LOG_FILE = Path("logs/events.jsonl")
RUN_ID = uuid.uuid4().hex[:8]  # one id per process run

def log_event(query, chunks, output, verdicts=None):
    LOG_FILE.parent.mkdir(exist_ok=True)  # prevents FileNotFoundError
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "run_id": RUN_ID,
        "query": query,
        "chunks": [
            {"id": c["id"], "score": float(c["score"]), "text": c["text"][:200]}
            for c in chunks
        ],
        "verdicts": verdicts or {"input": "not_run", "context": "not_run", "output": "not_run"},
        "output": output,
    }
    with open(LOG_FILE, "a", encoding="utf-8") as f:  # utf-8 matters on Windows
        f.write(json.dumps(record, default=str) + "\n")