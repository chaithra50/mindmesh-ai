import chromadb
import os

_chroma_client = None
_collection = None

def get_collection():
    global _chroma_client, _collection
    if _collection is None:
        _chroma_client = chromadb.PersistentClient(path="./chroma_data")
        _collection = _chroma_client.get_or_create_collection(
            name="mindmesh_knowledge",
            metadata={"hnsw:space": "cosine"}
        )
    return _collection

from groq import Groq
_groq_client = None

def get_anthropic():
    global _groq_client
    if _groq_client is None:
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError("GROQ_API_KEY not set")
        _groq_client = Groq(api_key=api_key)
    return _groq_client

_embedder = None

def get_embedder():
    global _embedder
    if _embedder is None:
        from sentence_transformers import SentenceTransformer
        _embedder = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedder

def embed(texts):
    model = get_embedder()
    return model.encode(texts, convert_to_numpy=True).tolist()
