# B2B Buying-Intent Waterfall Kit (n8n + Clay HTTP API + Claude/Cursor MCP)

Turn raw B2B company domains (or Shopify storefronts) into **0–100 scored buying-intent tables** and **factual cold-email hooks** using **three live public budget signals** — with **zero browser sessions, zero LinkedIn cookies, and zero Clay credit markup** (`<$0.005` per triple-checked company).

---

## Why We Built This (vs. 7-ATS Job Scrapers & Native Clay Credit Wrappers)

Most "free B2B intent workflows" suffer from two costly blind spots:
1. **ATS-only job scrapers (`Greenhouse / Lever / Ashby`) miss ~75% of companies** that host jobs on Workday, BambooHR, Personio, Rippling, or custom career portals — whereas **nearly 100% of active B2B employers syndicate open roles on LinkedIn**.
2. **Hiring alone is noisy** unless paired with **verified paid acquisition spend** (Google Search/YouTube Ads + LinkedIn Sponsored/Thought Leader Ads). Checking Google Ads Transparency and LinkedIn Ad Library manually or via headless browsers breaks constantly or burns expensive residential proxy GBs.

This open-source kit wires lightweight, synchronous HTTP REST endpoints (`256 MB`, zero cookies, zero residential proxy fees) directly into **n8n**, **Clay `HTTP API`**, **Claude / Cursor MCP**, or **Python**:

| Signal Layer | Apify REST Endpoint (`jun-labs`) | What It Resolves Per Company | Pay-Per-Event Cost |
| :--- | :--- | :--- | :--- |
| **1. Hiring Velocity & Firmographics** | [`jun-labs/linkedin-jobs-scraper`](https://apify.com/jun-labs/linkedin-jobs-scraper) (`company_hiring_check`) | Open roles, matched ICP roles, **verified `companyDomain`**, **exact integer `companyEmployeeCount`**, JD tech stack & canonical `companyLinkedInUrl` | `$0.00149` (`$1.49 / 1K`) |
| **2. Paid Search & YouTube Spend** | [`jun-labs/google-ads-transparency-scraper`](https://apify.com/jun-labs/google-ads-transparency-scraper) (`domain_ad_check`) | Exact-domain active Google Ads status, ad volume range, Search/Image/YouTube Video format mix, payer legal entity & ad copy hooks | `$0.00159` (`$1.59 / 1K`) |
| **3. Paid B2B Social & Agency Payer** | [`jun-labs/linkedin-ad-library-scraper`](https://apify.com/jun-labs/linkedin-ad-library-scraper) (`company_ad_check`) | Exact `companyId`-bound LinkedIn ads, executive Thought Leader ad count, **disclosed ad agency / payer entity** & landing URLs | `$0.00179` (`$1.79 / 1K`) |
| **4. DTC & Headless Shopify Leads** | [`jun-labs/shopify-products-and-leads-scraper`](https://apify.com/jun-labs/shopify-products-and-leads-scraper) (`store_leads`) | Classic + **Headless (Hydrogen/Next.js)** Shopify verification, merchant emails, catalog price stats & Klaviyo/Meta/TikTok pixels | `$0.00149` (`$1.49 / 1K`) |

> **Total Triple-Signal Cost**: **`$0.00487` per company** (`$0.49` per 100 companies). Apify's free starter tier includes **$5.00/month** in platform credits — enough to triple-check **~1,000 B2B companies every month for free**.

---

## Repository Contents

```text
b2b-intent-waterfall-kit/
├── workflows/
│   ├── n8n_b2b_hiring_and_ads_intent_waterfall.json      # Importable n8n v1 workflow (B2B SaaS / Agencies)
│   └── n8n_shopify_headless_and_ad_spy_enrichment.json   # Importable n8n v1 workflow (DTC / E-Com Agencies)
├── clay/
│   └── CLAY_HTTP_API_SETUP_GUIDE.md                      # Exact copy-paste Clay HTTP API columns ($0 Clay credits)
├── mcp/
│   └── claude_desktop_config.json                        # One-click MCP config for Claude Desktop, Cursor & Windsurf
├── examples/
│   └── run_b2b_intent_waterfall.py                       # Zero-dependency Python 3 stdlib CLI (with --dry-run)
└── N8N_CREATOR_TEMPLATE_SUBMISSION.md                    # n8n Workflow Template documentation & node breakdown
```

---

## Quickstart Option 1: Import into n8n (30 Seconds, Zero Community Nodes)

Both workflows use **100% built-in core n8n nodes** (`Manual Trigger`, `Code`, `HTTP Request` v4.2 with `executeOnce: true` batch protection) and work identically on **n8n Cloud** and **Self-Hosted n8n**.

1. In n8n, create a new workflow -> click **`...` ( top right ) -> Import from File...**
2. Select either:
   - `workflows/n8n_b2b_hiring_and_ads_intent_waterfall.json` *(B2B Hiring + Google Ads + LinkedIn Ads -> 0-100 Intent Score & Cold Email Icebreaker)*
   - `workflows/n8n_shopify_headless_and_ad_spy_enrichment.json` *(Shopify + Headless Store Leads + Tech Pixel Gap Detector + Google Shopping/YouTube Spend)*
3. Grab your free Apify API token at [console.apify.com/settings/integrations](https://console.apify.com/settings/integrations).
4. Open node **`1. Configure Targets & Token`**, paste your token + target domains, and click **Test Workflow**.

### Key Engineering Detail Inside the n8n Waterfall
Step 2 (`jun-labs/linkedin-jobs-scraper`) takes bare domains like `klaviyo.com` and automatically discovers the canonical `https://www.linkedin.com/company/klaviyo` URL (`companyId=784652`). Step 2b feeds that **exact LinkedIn company URL** into Step 4 (`jun-labs/linkedin-ad-library-scraper`), completely eliminating third-party partner-agency name collisions when checking LinkedIn Ad Library.

---

## Quickstart Option 2: Clay.com `HTTP API` Columns ($0 Clay Credit Markup)

See **[`clay/CLAY_HTTP_API_SETUP_GUIDE.md`](./clay/CLAY_HTTP_API_SETUP_GUIDE.md)** for copy-paste `POST` endpoints, JSON request bodies, conditional run formulas (`!!{{Domain}}`), and exact response field mappings (`[0].companyEmployeeCount`, `[0].isAdvertising`, `[0].paidForByEntities[0]`, etc.).

---

## Quickstart Option 3: Claude Desktop, Cursor & Windsurf (MCP Server)

Add [`mcp/claude_desktop_config.json`](./mcp/claude_desktop_config.json) to your MCP client configuration and replace `YOUR_APIFY_API_TOKEN`:

```json
{
  "mcpServers": {
    "b2b-intent-waterfall": {
      "url": "https://mcp.apify.com?actors=jun-labs/linkedin-jobs-scraper,jun-labs/google-ads-transparency-scraper,jun-labs/linkedin-ad-library-scraper,jun-labs/shopify-products-and-leads-scraper",
      "headers": {
        "Authorization": "Bearer YOUR_APIFY_API_TOKEN"
      }
    }
  }
}
```

### Example Prompts to Run in Claude / Cursor
- *"Check `klaviyo.com`, `linear.app`, and `monday.com` across LinkedIn Jobs, Google Ads Transparency, and LinkedIn Ad Library. Rank them 0–100 by GTM buying intent and draft a 2-sentence cold email referencing their exact open roles and active ad formats."*
- *"Find 20 remote Senior RevOps or Growth Marketing jobs posted in the United States in the last 7 days at non-staffing companies with 50–500 employees, enrich their corporate domains, and check which ones are actively running Google Ads."*
- *"Audit `gymshark.com` and `allbirds.com`: check if they use Headless Shopify, extract their merchant contact emails and installed pixels, and check how many YouTube video ads they are running on Google Ads Transparency."*

---

## Quickstart Option 4: Zero-Dependency Python CLI

Uses only the Python 3 standard library (`urllib.request`, `csv`, `json` — no `pip install` needed):

```bash
# 1. Run instant offline demo (0 API calls)
python examples/run_b2b_intent_waterfall.py --dry-run

# 2. Run live enrichment & export scored CSV
export APIFY_API_TOKEN="apify_api_YOUR_TOKEN"
python examples/run_b2b_intent_waterfall.py \
  --domains klaviyo.com linear.app monday.com \
  --out scored_b2b_leads.csv
```

---

## License

MIT — built and maintained by **[Jun Labs](https://apify.com/jun-labs)**.
