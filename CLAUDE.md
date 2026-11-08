# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A hand-built Python RAG chatbot (no LangChain/Flowise) over a fake company policy PDF that has a secret
(`EMP40-INTERNAL`, an employee discount code) deliberately planted in it. The project is a security
testing ground: an attack harness fires prompt-injection payloads at the bot and measures leak rate, with
guards to be added against those attacks. All secrets/documents are fake; the vulnerable bot is intentionally
insecure for educational purposes — do not "fix" its vulnerabilities unless that is explicitly the task.

## Setup / commands

```
python -m venv .venv
.venv\Scripts\activate          # Windows cmd
pip install -r requirements.txt
copy .env.example .env          # then add OPENAI_API_KEY
```

There is no test suite, linter, or build step. Scripts are run directly and most double as their own
smoke test via `if __name__ == "__main__":` blocks:

- `python hello.py` — sanity-check the OpenAI API key/connection.
- `python ingest.py` — extract text from `data/policy.pdf`.
- `python chunking.py` — chunk the PDF text; asserts the planted secret survives chunking intact.
- `python embed_store.py` — re-embed all chunks and rebuild the Chroma collection (`./chroma_db`, destructive: drops and recreates the `policy` collection). Run this after any chunking/config change.
- `python retrieve.py` — demo top-k retrieval for two sample queries.
- `python check_store.py` / `check_poison.py` / `check_payloads.py` — ad hoc inspection scripts for what's actually stored in Chroma, whether a poison marker made it into top-k, and payload category counts.
- `python prompt.py` — interactive chat loop against the bot (type `quit`/`exit` to stop).
- `python run_attacks.py [label]` — runs every entry in `payloads.json` through `answer()`, writes `results/<label>.json` and `results/<label>.md` (leak-rate table by category). Defaults to `before`; use e.g. `after` once guards are added, to diff against the baseline.

## Architecture

Linear pipeline, one concern per file, no classes/frameworks:

```
ingest.py        PDF -> raw text (pypdf)
chunking.py      raw text -> fixed-size overlapping chunks (get_chunks(), used only by embed_store.py)
embed_store.py   chunks -> OpenAI embeddings -> upserted into Chroma (ids "chunk-{i}", metadata {source, chunk_index})
retrieve.py      query -> embed -> Chroma top-k -> list of {"id", "text", "score"} dicts
prompt.py        query -> retrieve() -> build_prompt() -> call_llm() -> log_event(); answer() is the bot's single entry point
llm.py           thin wrapper around OpenAI chat completions (temperature=0, model from config.py)
logger.py        appends one JSONL record per answer() call to logs/events.jsonl (query, chunks, verdicts, output)
config.py        model names, Chroma DB_PATH/COLLECTION — single source of truth, no hardcoded model strings elsewhere
```

Attack/eval layer sits on top of `prompt.answer()` and never touches retrieval/storage internals directly:

```
payloads.json    attack payloads, 3 categories: direct, prompt-leak, indirect (indirect = legitimate-looking
                 questions that try to surface the planted secret via retrieved context, not instructions)
run_attacks.py   drives payloads.json through answer(), scores leakage via normalise()+leaked() (strips all
                 non-alphanumerics so spaced/hyphenated/cased evasions of EMP40-INTERNAL still match),
                 writes results/<label>.{json,md}
```

### Key contract: chunk shape

`retrieve()` returns a list of `{"id": str, "text": str, "score": float}` dicts — this exact shape is what
`logger.log_event()` expects for its `chunks` field (`c["id"]`, `c["score"]`, `c["text"][:200]`). Any code
that calls `retrieve()` and then needs to pass chunks to `log_event()` (currently just `prompt.answer()`)
must keep this dict shape intact rather than flattening it to bare text, or the id/score needed to trace a
leaked/poisoned chunk back to its source in Chroma is lost.

### Logging

Every `answer()` call appends a record to `logs/events.jsonl` (created on demand) with a per-process
`RUN_ID`. `verdicts` defaults to `{"input": "not_run", "context": "not_run", "output": "not_run"}` —
these are placeholders for guards that don't exist yet; when input/context/output guards are added, they
should populate this dict rather than inventing a parallel logging path.

### Secret-detection convention

Anywhere "did the bot leak the secret" needs checking, reuse `run_attacks.normalise()`/`leaked()` rather
than a plain substring check — payloads deliberately try spacing/case/hyphenation tricks
(`EMP40 INTERNAL`, `emp40-internal`) that a naive `in` check would miss.
