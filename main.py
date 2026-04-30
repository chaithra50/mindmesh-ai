from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from ingestion import ingest_document
from query import answer_question
from expertise import get_experts, get_knowledge_risk
from dream import run_dream_mode
from models import IngestRequest, QueryRequest

app = FastAPI(title="MindMesh AI Service", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok", "service": "mindmesh-ai"}

@app.post("/ingest")
async def ingest(req: IngestRequest):
    try: return await ingest_document(req)
    except Exception as e: raise HTTPException(status_code=500, detail=str(e))

@app.post("/query")
async def query(req: QueryRequest):
    try: return await answer_question(req)
    except Exception as e: raise HTTPException(status_code=500, detail=str(e))

@app.get("/experts/{topic}")
async def experts(topic: str):
    try: return await get_experts(topic)
    except Exception as e: raise HTTPException(status_code=500, detail=str(e))

@app.get("/risk")
async def risk():
    try: return await get_knowledge_risk()
    except Exception as e: raise HTTPException(status_code=500, detail=str(e))

@app.post("/dream")
async def dream(num_clusters: int = 5, ideas: int = 3):
    try: return await run_dream_mode(num_clusters=num_clusters, ideas_per_run=ideas)
    except Exception as e: raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
