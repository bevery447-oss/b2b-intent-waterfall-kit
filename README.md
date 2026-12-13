# Domain Hiring & Ad-Activity Waterfall Kit (n8n + Clay HTTP API + MCP + Python)

Deterministic multi-signal enrichment templates (**core-node n8n v1 JSONs**, **Clay `HTTP API` specs**, **MCP server config**, and a **zero-dependency Python 3 CLI**) that cross-check a list of company domains across **public LinkedIn job postings**, **Google Ads Transparency Center**, and **LinkedIn Ad Library**, joining everything into a single `0–100` activity score per domain.

---

## Technical Motivation

1. **Greenhouse / Lever / Ashby board checks miss ~75% of companies** that host openings on Workday, Rippling, BambooHR, Personio, or custom `/careers` portals, whereas nearly all active employers syndicate open roles to LinkedIn.
2. **Hiring counts without paid-media verification are noisy.** Cross-checking open roles against active creatives in Google Ads Transparency (`TEXT`, `IMAGE`, `VIDEO`) and LinkedIn Ad Library separates dormant job boards from teams actively running campaigns.
3. **Eliminating fuzzy brand-name collisions in LinkedIn Ad Library:** Stage 1 resolves bare domains (e.g. `klaviyo.com`) to their canonical `https://www.linkedin.com/company/<slug>` URL and numeric `companyId`, which Stage 3 uses to avoid matching third-party partner pages with similar names.

---

## Repository Layout

```text
b2b-intent-waterfall-kit/
├── workflows/
│   ├── n8n_b2b_hiring_and_ads_intent_waterfall.json      # 7-node n8n v1 workflow (LinkedIn Jobs + Google Ads + LinkedIn Ads)
│   └── n8n_shopify_headless_and_ad_spy_enrichment.json   # 5-node n8n v1 workflow (Classic/Headless Shopify Pixels + Google Ads)
├── examples/
│   └── run_b2b_intent_waterfall.py                       # Zero-dependency Python 3 stdlib CLI (includes offline --dry-run)
├── clay/
│   └── CLAY_HTTP_API_SETUP_GUIDE.md                      # Copy-paste Clay HTTP API column payloads & conditional formulas
├── mcp/
│   └── claude_desktop_config.json                        # MCP configuration for Claude Desktop, Cursor & Windsurf
└── N8N_CREATOR_TEMPLATE_SUBMISSION.md                    # Node-by-node documentation for n8n workflow templates
```

---

## Quickstart 1: n8n (`HTTP Request` + `Code` Core Nodes Only)

Both workflows use **100% built-in core n8n nodes** and run identically on **n8n Cloud** and **Self-Hosted n8n**.

1. In n8n, open **`...` (top right) -> Import from File...** (or **`Import from URL...`** using the raw GitHub URLs) and select one of the JSON files under [`workflows/`](./workflows/).
2. Open **`1. Configure Targets & Token`** and set your Apify API token (or for production deployments, move the token into a native n8n `Bearer Auth` credential on the `HTTP Request` nodes so secrets aren't persisted in execution JSON).
3. Wire an upstream source emitting `{ domain }` / `{ website }` items (or edit `defaultDomains`) and click **Test Workflow**.
   - *Batch sizing note*: Synchronous `/run-sync-get-dataset-items` timeouts are set to `180s` (`180000 ms`), which fits batches of **~10–25 domains** per call. Wrap Node 1 in `Loop Over Items` (`SplitInBatches`) for larger CSV lists.

### Key n8n Wiring Details
- **Preventing `N`-item batch fan-out (`executeOnce: true`):** Synchronous dataset endpoints return a top-level JSON array `[row1, row2, ...]`, which n8n unpacks into `N` items. Downstream `HTTP Request` nodes set `executeOnce: true`, and `2b. Collect Canonical Company URLs` (`runOnceForAllItems`) aggregates discovered `/company/<slug>` URLs into one deduplicated array.
- **Deterministic multi-key entity join:** Node 5 joins all three streams in plain JS (`companyLinkedInUrl` -> `companyId` -> `companyName` -> `topLandingDomains` / normalized domain fallback) without requiring an LLM merge step.

---

## Quickstart 2: Zero-Dependency Python CLI (Includes Offline `--dry-run`)

Uses only the Python 3 standard library (`urllib.request`, `csv`, `json` — no `pip install`):

```bash
# 1. Offline simulation with mock fixtures (0 API calls, no token needed)
python examples/run_b2b_intent_waterfall.py --dry-run

# 2. Live batch run exporting scored CSV
export APIFY_API_TOKEN="apify_api_YOUR_TOKEN"
python examples/run_b2b_intent_waterfall.py \
  --domains klaviyo.com linear.app monday.com \
  --out scored_domains.csv
```

---

## Quickstart 3: Clay `HTTP API` & Claude / Cursor MCP

- **Clay `HTTP API` column specs & response paths**: see [`clay/CLAY_HTTP_API_SETUP_GUIDE.md`](./clay/CLAY_HTTP_API_SETUP_GUIDE.md).
- **MCP server config** (`Claude Desktop`, `Cursor`, `Windsurf`): see [`mcp/claude_desktop_config.json`](./mcp/claude_desktop_config.json).

---

## Upstream HTTP Endpoints & Rate-Limit Notes

The `HTTP Request` nodes call synchronous Apify REST endpoints (`/v2/acts/<actor>/run-sync-get-dataset-items`) maintained by [`jun-labs`](https://apify.com/jun-labs) (you can also swap the 3 `HTTP Request` URLs for any custom scraper returning equivalent fields):

| Signal Stage | Actor Endpoint | Primary Mode | Event Rate |
| :--- | :--- | :--- | :--- |
| LinkedIn Jobs & Firmographics | [`jun-labs/linkedin-jobs-scraper`](https://apify.com/jun-labs/linkedin-jobs-scraper) | `company_hiring_check` | `$0.00149 / row` |
| Google Ads Transparency | [`jun-labs/google-ads-transparency-scraper`](https://apify.com/jun-labs/google-ads-transparency-scraper) | `domain_ad_check` | `$0.00159 / row` |
| LinkedIn Ad Library | [`jun-labs/linkedin-ad-library-scraper`](https://apify.com/jun-labs/linkedin-ad-library-scraper) | `company_ad_check` | `$0.00179 / row` |
| Classic & Headless Shopify | [`jun-labs/shopify-products-and-leads-scraper`](https://apify.com/jun-labs/shopify-products-and-leads-scraper) | `store_leads` | `$0.00149 / row` |

---

## License

MIT
