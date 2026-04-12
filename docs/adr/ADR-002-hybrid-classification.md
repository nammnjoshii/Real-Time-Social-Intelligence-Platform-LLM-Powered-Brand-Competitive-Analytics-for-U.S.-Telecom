# ADR-002: Hybrid Embedding + API Classification Routing

**Date:** March 2026
**Status:** Accepted

---

## Context

Classifying 1,500 posts per cycle requires assigning six labels per post: Pillar, Category, Theme, Topic, Sentiment, Intent, and Emotion. Sending all six in a single API call for all 1,500 posts would cost approximately $35–40 per cycle — exceeding the $15/cycle budget target set in the program charter.

Three classification strategies were evaluated:

```mermaid
quadrant-chart
    accTitle: Classification Strategy Comparison
    accDescr: Comparison of full API pass, hybrid routing, and embeddings-only strategies across cost efficiency and classification accuracy dimensions.
    x-axis Low Cost Efficiency --> High Cost Efficiency
    y-axis Low Classification Accuracy --> High Classification Accuracy
    quadrant-1 High cost efficiency, high accuracy
    quadrant-2 Low cost efficiency, high accuracy
    quadrant-3 Low cost efficiency, low accuracy
    quadrant-4 High cost efficiency, low accuracy
    Full API Pass: [0.15, 0.90]
    Hybrid Routing: [0.80, 0.85]
    Embeddings Only: [0.95, 0.45]
```

---

## Decision

Route Pillar and Category assignment through sentence-transformers embeddings (cosine similarity against pre-vectorized locked taxonomy). The AI API handles Theme, Topic, Sentiment, Intent, and Emotion only.

---

## Consequences

**What becomes easier:**
- 65–70% of Pillar/Category assignments resolved at near-zero token cost
- API cost reduced to ~$13–15/cycle — within budget target
- Embedding assignments are deterministic and fast (~2ms per post vs. ~800ms API call)
- Graceful fallback to full API pass if sentence-transformers is unavailable

**What becomes harder:**
- Adds `sentence-transformers` as a required dependency (~400MB model download)
- Taxonomy version change requires re-vectorizing the taxonomy embeddings before the next cycle
- Embedding model accuracy varies on edge-case posts (very short, heavily abbreviated) — handled by confidence gating

**Accepted trade-offs:** The accuracy trade-off at the Pillar/Category level is minimal — these are coarse-grained labels well-suited to cosine similarity. Semantic nuance is reserved for Theme, Topic, Sentiment, Intent, and Emotion where API reasoning is applied.
