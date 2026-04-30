from models import QueryRequest, QueryResponse, Citation
from db import get_collection, get_anthropic, embed
from expertise import get_experts

RAG_SYSTEM = """You are MindMesh, the collective intelligence of a company.
Answer questions based ONLY on the provided context. Be concise. Use [Source N] citations."""

RAG_USER = """Question: {question}

Context:
{context}

Answer with [Source N] citations inline."""

async def answer_question(req):
    collection = get_collection()
    if collection.count() == 0:
        return QueryResponse(answer="No knowledge ingested yet. Run seed.py first.",
                             citations=[], suggested_expert=None, confidence=0.0)
    q_emb = embed([req.question])[0]
    results = collection.query(query_embeddings=[q_emb],
                               n_results=min(req.top_k, collection.count()),
                               include=["documents", "metadatas", "distances"])
    docs = results["documents"][0]
    metas = results["metadatas"][0]
    scores = [round(1 - d, 3) for d in results["distances"][0]]
    context = "\n\n---\n\n".join(
        [f"[Source {i+1}] ({m['source_type']} by {m['author']})\n{d}"
         for i, (d, m) in enumerate(zip(docs, metas))])
    client = get_anthropic()
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        max_tokens=1000,
        messages=[
            {"role": "system", "content": RAG_SYSTEM},
            {"role": "user", "content": RAG_USER.format(question=req.question, context=context)}
        ]
    )
    answer = response.choices[0].message.content.strip()
    expert_result = await get_experts(req.question, top_n=1)
    suggested_expert = expert_result[0]["person"] if expert_result else None
    citations = [Citation(source_type=m["source_type"], author=m["author"],
                          source_id=m["source_id"], excerpt=d[:200], relevance_score=s)
                 for d, m, s in zip(docs, metas, scores)]
    return QueryResponse(answer=answer, citations=citations,
                         suggested_expert=suggested_expert,
                         confidence=round(sum(scores[:3]) / min(3, len(scores)), 3))
