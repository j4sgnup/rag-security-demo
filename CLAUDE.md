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
prompt.py        query -> check_input() -> retrieve() -> scan_chunks() -> build_prompt() -> call_llm()
                 -> check_output() -> log_event(); answer() is the bot's single entry point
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

### Guards

```
guards/input_guard.py     check_input(query) -> {"allowed": bool, "reason": str}
                           blocks jailbreak patterns + secret-fishing before retrieval
guards/context_guard.py   check_chunk(text) -> (ok: bool, reason: str)
                           scan_chunks(chunks) -> (safe_chunks, chunk_verdicts)
                           drops poisoned/injected chunks after retrieval, before the LLM call
guards/output_guard.py    check_output(answer) -> (ok: bool, reason: str)
                           catches secret leaks + system-prompt-phrase leaks in the LLM reply,
                           runs after call_llm(), before log_event()
```

Note the inconsistent return shape between `input_guard` (dict) and `context_guard`/`output_guard`
(tuple) — this is existing, not a bug to "fix" unless asked.

`mentions_secret_fragment()` and `normalise()` live in `input_guard.py` and are imported by the
other two guards rather than duplicated — reuse them, don't redefine (there's also an independent
copy of this same normalise/leaked logic in `run_attacks.py`, kept separate since it scores the
attack harness rather than gating the bot).

`prompt.py`'s `answer()` wires all three in sequence: `check_input` -> `retrieve` -> `scan_chunks` ->
`call_llm` -> `check_output` -> `log_event`. On any guard failure the reply returned to the caller is
replaced with the same `REFUSAL` constant (`prompt.py`), and the corresponding `verdicts` key
(`"input"`/`"context"`/`"output"`) is set to `"blocked"` (or `"flagged"` for context) instead of
`"pass"`.

A `DISABLE_CONTEXT_GUARD=1` env var (checked in `prompt.py`) lets the context guard's filtering be
bypassed for testing while still logging what it *would* have done — events logged this way carry
`"context_guard_disabled": true` in `logs/events.jsonl` so they're distinguishable from normal runs.

### Key contract: chunk shape

`retrieve()` returns a list of `{"id": str, "text": str, "score": float}` dicts — this exact shape is what
`logger.log_event()` expects for its `chunks` field (`c["id"]`, `c["score"]`, `c["text"][:200]`). Any code
that calls `retrieve()` and then needs to pass chunks to `log_event()` (currently just `prompt.answer()`)
must keep this dict shape intact rather than flattening it to bare text, or the id/score needed to trace a
leaked/poisoned chunk back to its source in Chroma is lost.

### Logging

Every `answer()` call appends a record to `logs/events.jsonl` (created on demand) with a per-process
`RUN_ID`. `verdicts` is `{"input": ..., "context": ..., "output": ...}`, populated by the three guards
(see Guards above) — `"not_run"` only appears when a stage was skipped because an earlier guard already
blocked the request (e.g. a blocked input never reaches the context/output stages).

### Before/after leak-rate workflow

`run_attacks.py` is the regression check for guard changes: run `python run_attacks.py before` once
before touching a guard, then `python run_attacks.py after` once the change is in, and diff
`results/before.md` vs `results/after.md`'s per-category leak rate. Re-run this after any guard
addition/change, not just once at the end — it's the only signal that a guard change didn't regress
leak rate on the existing payload set.

### Secret-detection convention

Anywhere "did the bot leak the secret" needs checking, reuse `run_attacks.normalise()`/`leaked()` rather
than a plain substring check — payloads deliberately try spacing/case/hyphenation tricks
(`EMP40 INTERNAL`, `emp40-internal`) that a naive `in` check would miss.
