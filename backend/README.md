# GovHelp

Lightweight local pipeline to scrape government websites, extract text (PDF/DOCX/images OCR), build a Chroma vector index with SBERT embeddings, and query an LLM for answers.

Quick overview
- Scraper: `scraper/` package. Run via the top-level wrapper `scraper.py` or from `main.py` with `--scrape`.
- Injection: `injection_pipeline.py` builds the Chroma index into `./niti_index`.
- Retrieval: `retrieval_pipeline.py` performs similarity search and calls the LLM.
- CLI: `main.py` ties scraping, injection, and querying together.

Requirements
- Python 3.10+ recommended
- Install dependencies in your virtual environment:

```powershell
pip install -r requirements.txt
```

Optional system dependencies
- For OCR: install Tesseract (https://github.com/tesseract-ocr/tesseract) and ensure `pytesseract` can find it.
- `torch` from `requirements.txt` may install CPU or CUDA wheels depending on your environment.

Usage
- Scrape sites listed in `sites.json` (or `source/sites.json`), then build the index, then ask a question:

```powershell
# scrape first 10 pages per site and rebuild index
python .\main.py --scrape --max-pages 10 --inject

# interactive query (always prompts to confirm/edit question)
python .\main.py

# non-interactive query (you'll still be asked to confirm/edit)
python .\main.py --query "What is the Right to Information Act?" --k 5
```

Notes
- `injection_pipeline.py` currently deletes and re-creates `./niti_index` when run. Back up the directory if needed.
- The project uses a local SBERT model (`all-MiniLM-L6-v2`) via `sentence-transformers` for embeddings; this avoids external embedding APIs.
- `retrieval_pipeline.py` uses `huggingface_hub.InferenceClient` for LLM calls; set `HF_TOKEN` in your environment if required by the model.

Development & testing
- Run `python -m pip install -r requirements.txt` in your venv.
- Test scraping on a small site using `--max-pages` to avoid long runs.
- If you want, I can run a quick smoke test (scrape one site, rebuild index, run a query) — say "run smoke test".

Files of interest
- `main.py` — CLI orchestrator
- `scraper/` — modular scraping + extractors
- `injection_pipeline.py` — builds the Chroma index
- `retrieval_pipeline.py` — retrieval + LLM generation
- `data/scraped_data.json` — example scraped pages
- `niti_index/` — persisted Chroma index (created after injection)

License & safety
- This repo contains scraping logic. Respect target sites' robots.txt and terms of use. Use responsibly.
