import os
from dotenv import load_dotenv
from langchain_community.vectorstores import Chroma
from sentence_transformers import SentenceTransformer
from huggingface_hub import InferenceClient


class SBERTEmbeddings:
    """Minimal wrapper around SentenceTransformer matching LangChain embedding interface."""
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)

    def embed_documents(self, texts):
        embs = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
        return embs.tolist()

    def embed_query(self, text: str):
        em = self.model.encode([text], convert_to_numpy=True, show_progress_bar=False)
        return em[0].tolist()

load_dotenv()

def get_vector_db():
    embeddings = SBERTEmbeddings(model_name="all-MiniLM-L6-v2")
    return Chroma(
        persist_directory="./niti_index",
        embedding_function=embeddings
    )

def retrieve_context(query, k=10):
    vector_db = get_vector_db()
    results = vector_db.similarity_search(query, k=k)
    return results

def generate_answer(query, retrieved_docs):
    client = InferenceClient(
        model="meta-llama/Llama-3.1-8B-Instruct",
        token=os.getenv("HF_TOKEN")
    )
    
    context_text = "\n\n".join([
        f"Source: {d.metadata.get('source_url')}\nContent: {d.page_content}" 
        for d in retrieved_docs
    ])

    messages = [
        {"role": "system", "content": "You are an expert on Government of India policies."},
        {"role": "user", "content": f"CONTEXT:\n{context_text}\n\nUSER QUESTION: {query}"}
    ]

    print("\n--- Generating Answer ---")
    response = ""
    # inside generate_answer(...) replace the loop with a guard
    for msg in client.chat_completion(messages=messages, max_tokens=800, temperature=0.1, stream=True):
        # ensure choices exist and have expected structure
        if not getattr(msg, "choices", None):
            # could log msg here for debugging
            continue
        choice = msg.choices[0]
        delta = getattr(choice, "delta", None)
        token = None
        if delta:
            token = getattr(delta, "content", None)
        # fallback: some versions return 'text' or 'token' fields
        if token is None:
            token = getattr(choice, "text", None) or getattr(msg, "generated_text", None)
        if token:
            response += token
            print(token, end="", flush=True)
    return response