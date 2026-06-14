import json
import os
import shutil
import sys
from pathlib import Path
from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from sentence_transformers import SentenceTransformer


class SBERTEmbeddings:
    """Minimal wrapper around SentenceTransformer matching LangChain embedding interface."""
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)

    def embed_documents(self, texts):
        # returns List[List[float]]
        embs = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
        return embs.tolist()

    def embed_query(self, text: str):
        em = self.model.encode([text], convert_to_numpy=True, show_progress_bar=False)
        return em[0].tolist()

load_dotenv()

# Always use scraper output at `scraper/output/extracted.json` as the canonical input.
data_path = Path("scraper") / "output" / "extracted.json"
if not data_path.exists():
    print(f"ERROR: Expected scraper output at {data_path} but file not found.")
    print("Run the scraper first to produce scraper/output/extracted.json, or copy a prepared file into that path.")
    print("Suggested command to run the full pipeline:")
    print("  python main.py --scrape --max-pages 50 --inject")
    sys.exit(1)

print(f"Using scraper output at {data_path} as input to injection pipeline.")
with open(data_path, 'r', encoding='utf-8') as f:
    data = json.load(f)

documents = []
skipped = 0
for item in data:
    title = item.get("title") or ""
    headings_list = item.get("headings") or []
    headings_text = "\n".join(headings_list)
    content = item.get("content") or ""

    # Skip completely empty entries
    if not (title.strip() or headings_text.strip() or content.strip()):
        skipped += 1
        continue

    full_text = f"Title: {title}\nHeadings: {headings_text}\n\nContent: {content}"

    metadata = {
        "source_url": item.get("url"),
        "domain": item.get("domain"),
        "title": title
    }
    documents.append(Document(page_content=full_text, metadata=metadata))
    
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000, 
    chunk_overlap=100,
    separators=["\n\n", "\n", " ", ""]
)
split_docs = text_splitter.split_documents(documents)

embeddings = SBERTEmbeddings(model_name="all-MiniLM-L6-v2")
persist_dir = "./niti_index"
if os.path.exists(persist_dir):
    shutil.rmtree(persist_dir)
    
vector_db = Chroma.from_documents(
    documents=split_docs,
    embedding=embeddings,
    persist_directory=persist_dir
)

num_input = len(data)
num_pages = len(documents)
num_chunks = len(split_docs)
print(f"Success: Indexed {num_chunks} chunks from {num_pages} pages (input {num_input} entries, skipped {num_input - num_pages}).")