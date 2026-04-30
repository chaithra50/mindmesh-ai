import json, random
from db import get_collection, get_anthropic

DREAM_PROMPT = """You are MindMesh in Dream Mode. Find surprising connections between these knowledge clusters and generate {ideas} innovation ideas.

Return ONLY valid JSON:
{{"ideas": [{{"name": "...", "insight": "...", "first_step": "..."}}]}}

Clusters:
{clusters}"""

async def run_dream_mode(num_clusters=5, ideas_per_run=3):
    collection = get_collection()
    if collection.count() < 10:
        return {"status": "insufficient_data",
                "message": "Need at least 10 documents ingested.", "ideas": []}
    all_docs = collection.get(include=["documents", "metadatas"])
    documents = all_docs.get("documents", [])
    metadatas = all_docs.get("metadatas", [])
    indices = random.sample(range(len(documents)), min(num_clusters * 3, len(documents)))
    clusters = {}
    for i in indices:
        a = metadatas[i]["author"]
        if a not in clusters: clusters[a] = []
        clusters[a].append(documents[i])
    parts = [f"[{a}]: {' '.join(c[:2])[:500]}" for a, c in list(clusters.items())[:num_clusters]]
    client = get_anthropic()
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        max_tokens=1500,
        messages=[{"role": "user", "content": DREAM_PROMPT.format(
            ideas=ideas_per_run, clusters="\n".join(parts))}]
    )
    raw = response.choices[0].message.content.strip()
    try:
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"): raw = raw[4:]
        return {"status": "ok", "ideas": json.loads(raw).get("ideas", [])}
    except:
        return {"status": "parse_error", "ideas": []}
