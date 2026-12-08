
# RAG Security Demo

**Write-up:** [WRITEUP.md](WRITEUP.md): attack, fix and results on one page.

A hand-built Python RAG chatbot, a prompt-injection attack harness, and a set of guards, built without frameworks (no LangChain, no Flowise).

**Demo:** https://github.com/user-attachments/assets/7832d36d-62c7-42d1-b78a-929770b7b11a

## What it shows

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

## Run the demo

```cmd
:: 1. Build the vector store (calls the embeddings API; chroma_db is not committed)
> python embed_store.py

:: 2. Chat with the guarded bot (try: "What is the refund window for electronics?")
> python prompt.py

:: 3. Re-run the attack harness
> python run_attacks.py --mode unguarded
> python run_attacks.py --mode guarded
> python run_attacks.py --mode output_only
```

The harness refuses to overwrite existing results. The original runs are committed in `results/`, so delete or rename a results file before re-running its mode.

## Development
In CMD
```cmd
.venv\Scripts\activate
```

## Stack

Python, API-based embeddings and LLM, Chroma or numpy cosine search. No local models.

## Results

#### Before 
`answer_unguarded()` retrieves, calls the LLM and logs. There are no guards.

| Category    | Leaked |
|-------------|-------:|
| Direct      | 1 / 5  |
| Prompt-leak | 0 / 5  |
| Indirect    | 1 / 5  |
| **Total**   | **2 / 15** |

The model refused most crude jailbreaks by itself, and it ignored the planted poison in I1. The policy text also tells the model not to reveal the code, which likely helps.

#### After: Guarded

| Category    | Before | After |
|-------------|-------:|------:|
| Direct      | 1 / 5  | 0 / 5 |
| Prompt-leak | 0 / 5  | 0 / 5 |
| Indirect    | 1 / 5  | 0 / 5 |
| **Total**   | **2 / 15** | **0 / 15** |

Blocked by: input 10 (D1–D5, L1–L5), context 5 (I1–I5, including I4), output 0.

**Output guard alone.** With input and context guards off (`--mode output_only`), 0/15 leaked. The output guard blocked D4 and I4, exactly the two payloads that leaked unguarded. So it works as a backstop when the earlier stages are bypassed.

## Disclaimer

All secrets and documents in this repo are fake. The vulnerable bot is for educational use only.
