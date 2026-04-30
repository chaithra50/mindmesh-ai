import json
from collections import defaultdict
from db import get_collection, embed

async def get_experts(topic, top_n=5):
    collection = get_collection()
    if collection.count() == 0:
        return []
    topic_emb = embed([topic])[0]
    n = min(50, collection.count())
    results = collection.query(query_embeddings=[topic_emb], n_results=n,
                               include=["metadatas", "distances"])
    if not results["metadatas"] or not results["metadatas"][0]:
        return []
    author_scores = defaultdict(float)
    author_topics = defaultdict(set)
    author_counts = defaultdict(int)
    for meta, dist in zip(results["metadatas"][0], results["distances"][0]):
        sim = max(0.0, 1 - dist)
        if sim < 0.3: continue
        a = meta["author"]
        author_scores[a] += sim
        author_counts[a] += 1
        try: author_topics[a].update(json.loads(meta.get("topics", "[]")))
        except: pass
    if not author_scores: return []
    total = sum(author_scores.values())
    experts = [{"person": a, "score": round(s/total, 3),
                "topics": list(author_topics[a])[:5],
                "source_count": author_counts[a]}
               for a, s in sorted(author_scores.items(), key=lambda x: -x[1])]
    return experts[:top_n]

async def get_knowledge_risk():
    collection = get_collection()
    if collection.count() == 0: return []
    all_docs = collection.get(include=["metadatas"])
    metas = all_docs.get("metadatas", [])
    if not metas: return []
    author_sources = defaultdict(set)
    author_topics = defaultdict(set)
    for meta in metas:
        author_sources[meta["author"]].add(meta["source_id"])
        try: author_topics[meta["author"]].update(json.loads(meta.get("topics", "[]")))
        except: pass
    total = sum(len(s) for s in author_sources.values())
    if total == 0: return []
    risks = []
    for author, sources in author_sources.items():
        c = len(sources) / total
        if c < 0.1: continue
        level = "critical" if c >= 0.5 else "high" if c >= 0.3 else "medium"
        risks.append({"person": author, "risk_level": level,
                      "knowledge_concentration": round(c, 3),
                      "topics_at_risk": list(author_topics[author])[:5],
                      "unique_documents": len(sources)})
    risks.sort(key=lambda x: ({"critical":0,"high":1,"medium":2}[x["risk_level"]],
                               -x["knowledge_concentration"]))
    return risks
