# RAG Security Demo

A hand-built Python RAG chatbot, a prompt-injection attack harness, and a set of guards, built without frameworks (no LangChain, no Flowise).

**Status:** work in progress. Results, write-up and demo recording will be added on completion.

## What it will show

1. A deliberately vulnerable RAG bot over a fake company policy PDF containing a planted secret.
2. An attack harness firing direct, prompt-leak and indirect injection payloads at it.
3. Input, context and output guards, plus before/after results.

## Attack harness

```bash
python run_attacks.py --mode unguarded   # baseline, no guards -> results/results_before.json
python run_attacks.py --mode guarded     # guards enabled      -> results/results_after.json
python run_attacks.py --mode output_only # output guard alone  -> results/results_output_only.json
```

Each run prints total leaks and a count of which guard stage (`input`/`context`/`output`/`none`)
acted on each payload. Refuses to overwrite an existing results file for that mode.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env   # then add your API key
python scripts/hello.py
```

## Development
In CMD
```cmd
.venv\Scripts\activate
```

## Stack

Python, API-based embeddings and LLM, Chroma or numpy cosine search. No local models.

## Disclaimer

All secrets and documents in this repo are fake. The vulnerable bot is for educational use only.