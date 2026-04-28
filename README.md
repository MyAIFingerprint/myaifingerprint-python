# MyAIFingerprint

**Audit how AI models perceive any public entity. 3 lines of Python.**

Official Python SDK for the MyAIFingerprint hosted API: multi-model audits, consensus, timeline, drift, directory search, and hosted IRT artifact analysis behind one API key.

```python
from myaifingerprint import MAIF

client = MAIF("your-api-key")
result = client.audit("Elon Musk")
```

That's it. You just queried 7+ AI models, synthesized their responses into a single consensus, mapped the entity's network, and got a visibility score. In 3 lines.

---

## Install

```bash
pip install myaifingerprint
```

## Get Your API Key

1. Go to [myaifingerprint.com/settings](https://myaifingerprint.com/settings)
2. Click "Generate API Key"
3. Set it as an environment variable or pass it directly:

```bash
export MAIF_API_KEY="your-api-key"
```

```python
# Or pass directly
client = MAIF("your-api-key")
```

---

## What You Get

### One-Shot Audit

```python
result = client.audit("Sam Altman")

print(result.visibility_score)        # 87
print(result.identity)                # "CEO of OpenAI..."
print(result.consensus.consensus_page)  # Full AI consensus analysis
print(result.models_queried)          # 7
print(result.total_cost)              # 0.0043
print(result.network)                 # Connected entities
```

### Raw Model Responses (No Consensus)

```python
raw = client.audit_raw("Anthropic", entity_type="business")
# Returns individual model snapshots without Gemini synthesis
# Cheaper: use when you want model-level data
```

### Browse the Directory

```python
politicians = client.browse("politician", per_page=20)
for entity in politicians.items:
    print(f"{entity.name} - {entity.city}")
```

### Search

```python
results = client.search("artificial intelligence")
for entity in results.items:
    print(f"{entity.name} ({entity.entity_type})")
```

### Perception Timeline (History)

```python
timeline = client.timeline(entity_id)
for entry in timeline:
    print(f"{entry.audit_date}: visibility={entry.visibility}")
```

### Drift Detection (Mutations)

```python
mutations = client.mutations(entity_id)
for m in mutations:
    print(f"{m.field}: {m.old_value} -> {m.new_value}")
```

### Snapshot Diff

```python
diff = client.diff(entity_id, old_snapshot_id, new_snapshot_id)
# Side-by-side comparison of how perception changed
```

### IRT Artifact Engine

```python
artifact = client.submit_artifact(
    entity_id,
    "April testimony",
    "2026-04-15",
    artifact_type="speech",
    content_text="...",
    operator_email="ops@example.com",
    auto_analyze=True,
)

analysis = client.artifact(artifact["artifact_id"])
client.analyze_artifact(artifact["artifact_id"])
```

---

## Async Support

```python
import asyncio
from myaifingerprint import AsyncMAIF

async def main():
    async with AsyncMAIF() as client:
        # Run 5 audits concurrently
        results = await asyncio.gather(
            client.audit("OpenAI"),
            client.audit("Anthropic"),
            client.audit("Google DeepMind"),
            client.audit("Meta AI"),
            client.audit("xAI"),
        )
        for r in results:
            print(f"{r.entity.name}: {r.visibility_score}")

asyncio.run(main())
```

---

## Entity Types

| Type | Description |
|------|-------------|
| `politician` | Government officials, candidates |
| `business` | Companies, organizations |
| `ai_model` | AI systems, LLMs |
| `creator` | Content creators, artists |
| `public_figure` | Celebrities, thought leaders |
| `event` | News events, conferences |
| `individual` | Private individuals |
| `military` | Military entities |
| `professional` | Doctors, lawyers, etc. |
| `auto` | Let the API detect the type |

---

## Why Use the API vs Self-Hosting?

| Feature | API (this SDK) | Self-Hosted |
|---------|:-:|:-:|
| **Setup** | `pip install` + 1 API key | 5+ LLM API keys, Supabase, Redis, 40+ modules |
| **Time to first audit** | 30 seconds | Hours to days |
| **Cost** | Pay per audit | $50+/mo in raw API keys alone |
| **History + Drift** | Built-in | Build it yourself |
| **Persona Hosting** | Hosted directory pages | Build your own frontend |
| **Network Maps** | Grok-powered entity graphs | Wire up Grok yourself |
| **Press Releases** | Auto-generated | Build your own templates |
| **Consensus Synthesis** | Gemini-powered | Manage Gemini prompts yourself |
| **Scheduled Re-audits** | Automatic | Build your own scheduler |
| **Email Digests** | Built-in | Wire up Resend yourself |

**The API gives you the full intelligence platform. Self-hosting gives you a weekend project.**

---

## Pricing

| Tier | Audits/day | History | Network | Press Releases | Price |
|------|:--:|:--:|:--:|:--:|:--:|
| **Free** | 3 | No | No | No | $0 |
| **Builder** | 50 | Yes | Yes | No | $29/mo |
| **Pro** | 500 | Yes | Yes | Yes | $99/mo |
| **Enterprise** | Unlimited | Yes | Yes | Yes | Contact us |

Get your key at [myaifingerprint.com/pricing](https://myaifingerprint.com/pricing)

---

## Error Handling

```python
from myaifingerprint import MAIF, AuthenticationError, RateLimitError, NotFoundError

client = MAIF("your-api-key")

try:
    result = client.audit("Someone Nobody Knows")
except AuthenticationError:
    print("Bad API key")
except RateLimitError as e:
    print(f"Slow down. Retry after {e.retry_after}s")
except NotFoundError:
    print("Entity not found")
```

---

## Environment Variables

| Variable | Description |
|----------|-------------|
| `MAIF_API_KEY` | Your API key (alternative to passing in constructor) |
| `MAIF_BASE_URL` | Override base URL (default: `https://myaifingerprint.com`) |

---

## Examples

See the [examples/](examples/) folder:
- [quick_audit.py](examples/quick_audit.py) - 3-line audit
- [compare_leaders.py](examples/compare_leaders.py) - compare multiple entities
- [track_drift.py](examples/track_drift.py) - monitor perception changes
- [async_audit.py](examples/async_audit.py) - concurrent async audits
- [local_business.py](examples/local_business.py) - local business audit

---

## How It Works

```
Your Code
  -> MAIF SDK
  -> MyAIFingerprint API
  -> Grok, Gemini, DeepSeek, GPT-4o, Together, Claude, Qwen, Kimi
  -> Gemini consensus synthesis
  -> AuditResult
```

One SDK call. 7+ models. Unified intelligence.

---

## License

MIT. Use it however you want.

Built by [MyAIFingerprint.com](https://myaifingerprint.com) to track how AI sees the world.

