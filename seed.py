import requests

BASE_URL = "http://localhost:8000"
DOCS = [
    {"content": "Raj merged Redis caching for payment service. Latency dropped from 800ms to 120ms. Cache TTL is 15 minutes. See PR #342.", "source_type": "slack", "author": "priya", "source_id": "slack_001"},
    {"content": "Payment service uses Stripe. Flow: frontend -> API gateway -> payment-service -> Stripe. Raj wrote 80% of payment code. Key files: payment_processor.go, stripe_client.go. Known issue: webhook retries on timeout JIRA-1204.", "source_type": "notion", "author": "raj", "source_id": "notion_001"},
    {"content": "Customer support: 200+ complaints about slow checkout. Spinner hangs over 3 seconds, double charge bug on retry, users want one-click checkout like Amazon. Priority HIGH.", "source_type": "email", "author": "support_team", "source_id": "email_001"},
    {"content": "Sketched one-click checkout UX. Store payment method after first purchase, show single Buy Now button. Reduces checkout from 5 steps to 1. Needs backend support - talk to Raj.", "source_type": "slack", "author": "mike_design", "source_id": "slack_002"},
    {"content": "Deployed new auth service. JWT with 24h expiry plus refresh tokens. Signing key rotated every 30 days via AWS KMS. OAuth2 flows: Google, Slack, GitHub. Rate limiting 100 req/min via Redis.", "source_type": "github", "author": "priya", "source_id": "github_001"},
    {"content": "Q2 goal: P95 checkout latency under 200ms. Current P95 is 1.2 seconds. Budget approved. Raj is tech lead. Milestones: Redis caching done, DB optimization next, then CDN.", "source_type": "notion", "author": "sarah", "source_id": "notion_002"},
]

print("Seeding MindMesh...\n")
for doc in DOCS:
    r = requests.post(f"{BASE_URL}/ingest", json=doc)
    if r.status_code == 200:
        res = r.json()
        print(f"OK [{doc['source_type']}] by {doc['author']} — topics: {res['topics']}")
    else:
        print(f"Error: {r.text}")

print("\nTest query...")
r = requests.post(f"{BASE_URL}/query", json={"question": "How does the payment system work?", "top_k": 4})
res = r.json()
print(f"\nAnswer: {res['answer']}")
print(f"Expert: {res['suggested_expert']}")

print("\nKnowledge Risk:")
for item in requests.get(f"{BASE_URL}/risk").json():
    print(f"  {item['risk_level'].upper()} - {item['person']} ({item['knowledge_concentration']*100:.0f}% of knowledge)")
