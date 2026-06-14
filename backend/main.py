import os
import pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import retrieval_pipeline

path = Path('.')/'.env.local'
load_dotenv(dotenv_path = path)

if not os.getenv('HF_TOKEN'):
    print("HF_TOKEN is not in the environment variables")

K = 5

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins = ["*"],
    allow_credentials = True,
    allow_methods = ["*"],
    allow_headers = ["*"],
)
class Query(BaseModel):
    question: str

@app.post("/api/chat") 
async def ask_question(request: Query):
    user_query = request.question.strip()
    if not user_query:
        raise HTTPException(status_code = 400, detail = "Question cannot be empty")
    try:
        docs = retrieval_pipeline.get_docs(user_query, K)
        if not docs:
            return {"answer": "No relevant documents found."}
        answer = retrieval_pipeline.generate_answer(user_query, docs)
        return {
            "answer": answer,
            "docs": [getattr(doc, 'metadata', {}) for doc in docs]
        }
    except Exception as e:
        printf("Error occurred while processing the request:", str(e))
        raise HTTPException(status_code = 500, detail = str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host = "127.0.1", port = 8000, reload = True)
