import json, uuid
from datetime import datetime, timezone
from pathlib import Path

LOG_FILE = Path("logs/events.jsonl")
RUN_ID = uuid.uuid4().hex[:8]  # one id per process run

def log_event(query, chunks, output, verdicts=None, chunk_verdicts=None, context_guard_disabled=False):
    LOG_FILE.parent.mkdir(exist_ok=True)
    chunk_verdicts = chunk_verdicts or []
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "run_id": RUN_ID,
        "query": query,
        "chunks": [
            {"id": c["id"], "score": float(c["score"]), "text": c["text"][:200],
             "ok": v["ok"], "reason": v["reason"]}
            for c, v in zip(chunks, chunk_verdicts)
        ] if chunk_verdicts else [
            {"id": c["id"], "score": float(c["score"]), "text": c["text"][:200]}
            for c in chunks
        ],
        "verdicts": verdicts or {"input": "not_run", "context": "not_run", "output": "not_run"},
        "context_guard_disabled": context_guard_disabled,
        "output": output,
    }
    with open(LOG_FILE, "a", encoding="utf-8") as f: 
        f.write(json.dumps(record, default=str) + "\n")