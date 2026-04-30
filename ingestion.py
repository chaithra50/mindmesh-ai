import json
from models import IngestRequest, IngestResponse
from db import get_collection, get_anthropic, embed

def chunk_text(text, chunk_size=400, overlap=80):
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunks.append(" ".join(words[start:end]))
        start += chunk_size - overlap
    return chunks

ENTITY_PROMPT = """Extract people, projects, and topics from this text.
Return ONLY a JSON object, no explanation, no markdown, no backticks.
Example output: {{"people": ["Alice"], "projects": ["payment-service"], "topics": ["caching"]}}

Text: {text}"""

async def extract_entities(text):
    client = get_anthropic()
    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            max_tokens=500,
            messages=[{"role": "user", "content": ENTITY_PROMPT.format(text=text[:3000])}]
        )
        raw = response.choices[0].message.content.strip()
        # Clean up any markdown or escaped quotes
        raw = raw.replace('\\"', '"')
        if "```" in raw:
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        # Find the JSON object
        start = raw.find("{")
        end = raw.rfind("}") + 1
        if start != -1 and end > start:
            raw = raw[start:end]
        return json.loads(raw)
    except Exception as e:
        print(f"Entity extraction failed: {e}, using defaults")
        return {"people": [], "projects": [], "topics": []}

async def ingest_document(req):
    collection = get_collection()
    entities = await extract_entities(req.content)
    all_entities = entities.get("people", []) + entities.get("projects", [])
    topics = entities.get("topics", [])
    chunks = chunk_text(req.content)
    embeddings = embed(chunks)
    ids, metadatas, documents = [], [], []
    for i, (chunk, emb) in enumerate(zip(chunks, embeddings)):
        ids.append(f"{req.source_id}_chunk_{i}")
        documents.append(chunk)
        metadatas.append({
            "author": req.author,
            "source_type": req.source_type.value,
            "source_id": req.source_id,
            "chunk_index": i,
            "topics": json.dumps(topics),
            "entities": json.dumps(all_entities),
            "timestamp": req.timestamp or "",
        })
    collection.upsert(ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas)
    return IngestResponse(doc_id=req.source_id, entities_extracted=all_entities,
                          topics=topics, author=req.author, chunk_count=len(chunks))
