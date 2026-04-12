# ADR-003: Credential-Free Social Media Ingestion

**Date:** February 2026
**Status:** Accepted

---

## Context

Ingesting social media posts from Reddit, X (Twitter), and other platforms requires either official API access (with credentials, rate limits, and platform approval) or credential-free access via public endpoints. The program needs 1,500 posts per cycle with minimal operational overhead.

Two strategies were evaluated:

```mermaid
quadrant-chart
    accTitle: Ingestion Strategy Comparison
    accDescr: Comparison of official API access versus credential-free collectors across operational overhead and data reliability dimensions.
    x-axis Low Operational Overhead --> High Operational Overhead
    y-axis Low Data Reliability --> High Data Reliability
    quadrant-1 High overhead, high reliability
    quadrant-2 Low overhead, high reliability
    quadrant-3 Low overhead, low reliability
    quadrant-4 High overhead, low reliability
    Official APIs: [0.85, 0.90]
    Credential-Free: [0.25, 0.65]
```

---

## Decision

Use credential-free collectors exclusively:
- Reddit JSON API (public, no auth required)
- Nitter RSS feeds (public X/Twitter mirror, 8-instance fallback list)
- YouTube comment downloader via yt-dlp
- Trustpilot public review scraper
- Google Play public review scraper

---

## Consequences

**What becomes easier:**
- Zero credential rotation or API key management
- No platform approval process or developer account required
- Ingestion layer has no secrets dependencies — ops overhead is minimal
- New collectors can be added without credential provisioning

**What becomes harder:**
- Limited to public data only — no private posts, no authenticated engagement metrics
- Nitter instance availability is variable — requires an 8-instance fallback list with health checks
- Platform changes (e.g., Nitter instance shutdowns) require fallback list maintenance
- Post volume is not guaranteed — minimum threshold gate (1,200 posts) triggers alert if not met

**Accepted trade-offs:** Public data is sufficient for the program's competitive intelligence objective. Authenticated engagement metrics (likes, shares per post) are not required for NSS, intent, or emotion analysis. The operational simplicity gain outweighs the data limitation.
