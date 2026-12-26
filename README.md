# DocuMind — Local LLM Document Assistant

**One-line description:** A local LLM-powered document Q&A assistant that retrieves relevant evidence with BM25 RAG, generates grounded answers with citations using Ollama, and evaluates retrieval and response validation.

DocuMind is a portfolio-ready Python prototype focused on context engineering, structured prompts, LLM integration and measurable retrieval. It works with PDF, TXT and Markdown documents; a fictional research guide is included to try immediately.

## Features

- Document ingestion with page metadata, overlapping passage chunking, and BM25 ranking.
- Retrieval-augmented generation (RAG) using an Ollama-served LLM (default: Llama 3.2).
- Separate system instructions and JSON-encoded user question / retrieved evidence.
- Structured JSON output, source-ID validation, and abstention on missing or malformed evidence.
- Streamlit interface displaying retrieved passages and their source pages.
- Retrieval-only mode without a model, unit tests, evaluation CLI and GitHub Actions CI.

## Architecture

```mermaid
flowchart LR
    A[PDF / TXT / Markdown] --> B[Extract and chunk]
    B --> C[BM25 index]
    Q[User question] --> C
    C --> D[Top-k passages with source IDs]
    D --> E[Grounding prompt + structured output]
    Q --> E
    E --> F[Ollama LLM]
    F --> G[Validate source IDs]
    G --> H[Answer or abstention]
    D --> I[Evidence panel]
```

## Quick start (Windows, macOS or Linux)

Requires Python 3.10+.

1. Download / clone this repository and open a terminal in its folder.
2. Create a virtual environment and install dependencies.

   ```bash
   python -m venv .venv
   ```

   Windows: `.venv\Scripts\activate`   
   macOS/Linux: `source .venv/bin/activate`

   ```bash
   python -m pip install -r requirements.txt
   ```

3. Install Ollama from https://ollama.com/download and download the model:
   
   ```bash
   ollama pull llama3.2
   ```

   Make sure Ollama is running locally. If needed, run `ollama serve` in a separate terminal.

4. Launch the app:

   ```bash
   python -m streamlit run app.py
   ```

   Streamlit will print the local browser URL. Try the sample guide, or upload your own files. Select **Retrieval only** to test the retrieval without Ollama.

## Example questions

- How is the final report evaluated?
- When do applications close?
- What is the monthly cloud budget?
- What is the capital of Mars? (An out-of-scope question should be declined.)

The demo guide describes a fictional organization, not a real research opportunity.

## Prompt and context engineering

The retriever sends only the top-k passages instead of an entire document. Each passage carries a stable ID, filename, page and text. The system prompt constrains the model to use those passages as evidence, ignore embedded instructions, and explicitly abstain when evidence is insufficient. Ollama is called through its local HTTP API with a JSON schema and temperature zero.

The response validator rejects missing citations, unrecognized/unretrieved references and malformed output. Citation membership is checked programmatically; semantic entailment is not. The prompt reduces but cannot eliminate prompt-injection and hallucination risks.

## Evaluation and testing

```bash
python -m unittest discover -s tests -v
python evaluate.py
```

Recorded local results for the included synthetic evaluation set:

| Check | Result |
| --- | --- |
| Unit tests | 12 / 12 passed |
| Retrieval Recall@1 | 4 / 4 |
| Retrieval Recall@3 | 4 / 4 |
| No-match abstention | 1 / 1 |

These small, handcrafted cases are smoke tests, not a general accuracy benchmark. Model outputs in unit tests are mocked. To test actual LLM answers with the local model:

```bash
python evaluate.py --live --model llama3.2
```

Live evaluation checks answer keyword match, citation provenance and abstention. It is a heuristic, not a human-verified factuality assessment. No live-model score is claimed in this initial package.

## Repository structure

```
app.py                     Streamlit UI
documind/retrieval.py       Chunking and BM25 index
documind/engine.py          Prompt construction, Ollama integration, validation
documind/loaders.py         PDF and plain-text loading
examples/field-guide.md     Fictional demo content
tests/test_core.py          Automated unit tests
evaluate.py                Retrieval and optional live-model evaluation
requirements.txt           Runtime dependencies
.github/workflows/tests.yml CI workflow
```

## Limitations and future work

- BM25 is lexical; paraphrases and synonyms can be missed. Hybrid dense embeddings and reranking are natural improvements.
- Scanned PDFs need OCR before upload; tables and complex layouts may extract imperfectly.
- Sources are references, not verified proofs. Evidence quality still depends on the extractor, retrieval and model.
- The prototype is local-first and in-memory; it is not a hardened multi-user deployment.
- Evaluate on a larger set of real and adversarial questions before production use.

## Technology

Python · Streamlit · Ollama · Llama 3.2 · BM25 · RAG · JSON-schema structured outputs · unittest · GitHub Actions
