# Official `n8n.io/workflows` Creator Portal Submission Package

Submit both validated workflows at **[https://creators.n8n.io](https://creators.n8n.io)** to get permanent organic search & AI-assistant discovery inside n8n's official template library (`n8n.io/workflows`).

---

## Submission #1: B2B Triple-Signal Buying-Intent Waterfall

- **JSON File to Upload**: `workflows/n8n_b2b_hiring_and_ads_intent_waterfall.json`
- **Template Title**:
  `Score B2B Domains for Buying Intent with LinkedIn Jobs, Google Ads & LinkedIn Ads (via Apify)`
- **Categories**: `Sales`, `Marketing`, `Lead Generation`
- **Copy-Paste Description for Creator Portal**:

```markdown
## Who is this for?
B2B GTM engineers, RevOps teams, outbound agencies, and founders who want to enrich raw company domains with **verified live budget signals** before spending outreach or contact-enrichment credits — without maintaining fragile browser sessions or LinkedIn cookies.

## What problem does this workflow solve?
 ATS-only job scrapers (Greenhouse/Lever/Ashby) miss ~75% of companies using Workday, BambooHR, or custom career sites, and hiring signals alone are noisy without proof of active paid-acquisition spend. This workflow checks **100% of LinkedIn employers** plus **Google Ads Transparency** and **LinkedIn Ad Library** in three synchronous batch HTTP calls (`<$0.005` per company total, covered by Apify's free $5/mo starter tier).

## How it works
1. **Configure Targets & Token**: Normalizes and deduplicates your list of target B2B domains and defines your target buyer role keywords (e.g., `RevOps`, `Growth`, `Account Executive`).
2. **LinkedIn Hiring & Headcount Check**: Calls `jun-labs/linkedin-jobs-scraper` (`company_hiring_check`) via Apify's synchronous REST endpoint to return active job counts, matched ICP roles, JD tech stack, **exact integer employee count**, and the canonical `https://www.linkedin.com/company/<slug>` URL.
3. **Prepare Exact Ad-Check Targets**: Passes the verified LinkedIn Company URLs downstream to eliminate partner-agency name collisions in LinkedIn Ad Library.
4. **Google Ads Spend Check**: Calls `jun-labs/google-ads-transparency-scraper` (`domain_ad_check`) with strict exact-domain binding to detect active Google Search, Display, and YouTube Video ads.
5. **LinkedIn Ads & Agency Payer Check**: Calls `jun-labs/linkedin-ad-library-scraper` (`company_ad_check`) to detect recent LinkedIn sponsored creatives, executive Thought Leader ads, and disclosed paying ad agencies.
6. **Score 0-100 Buying Intent & Cold Email Hooks**: Joins all three signals into one clean record per company, assigns a deterministic `0-100` score (`HOT_TIER_1` / `WARM_TIER_2` / `COLD_TIER_3`), and generates a factual, zero-hallucination cold outreach icebreaker.

## Setup instructions
1. Get a free Apify API token ($5/month free platform credit included) at https://console.apify.com/settings/integrations.
2. Open node **`1. Configure Targets & Token`** and paste your `apifyApiToken` (or set `APIFY_API_TOKEN` in your self-hosted n8n environment) along with your target domains.
3. Click **Test workflow** — or replace the Manual Trigger + domain list with an upstream Google Sheets, HubSpot, Airtable, or Webhook node.
```

---

## Submission #2: Shopify DTC Agency Lead Qualifier (Headless + Pixels + Google Ads)

- **JSON File to Upload**: `workflows/n8n_shopify_headless_and_ad_spy_enrichment.json`
- **Template Title**:
  `Qualify Shopify & Headless DTC Brands by Tech Pixels, Emails and Google Ads Spend (via Apify)`
- **Categories**: `Sales`, `Marketing`, `E-Commerce`
- **Copy-Paste Description for Creator Portal**:

```markdown
## Who is this for?
DTC marketing agencies (CRO, Klaviyo retention, paid social, YouTube creative studios) and e-commerce SaaS sales teams qualifying Shopify merchant domains at scale.

## How it works
1. **Configure Store Domains & Token**: Normalizes target storefront domains.
2. **Extract Shopify Store Leads & Pixels**: Calls `jun-labs/shopify-products-and-leads-scraper` (`store_leads` mode with Headless Hydrogen/Next.js fallback) to extract verified merchant emails, HQ location, SKU count, average product price, and installed apps/pixels (`Klaviyo`, `Meta Pixel`, `TikTok Pixel`, `Shop Pay`).
3. **Check Google Shopping & YouTube Ad Spend**: Calls `jun-labs/google-ads-transparency-scraper` (`domain_ad_check`) to verify active Google Search/Shopping/YouTube ad volume.
4. **Qualify DTC Brands & Detect Pixel Gaps**: Scores each brand `0-100` and flags actionable agency pitch angles (e.g., *"Paying for Google Ads traffic without Klaviyo retention pixel detected"* or *"Running Search/Shopping ads with 0 YouTube video creatives"*).

## Setup instructions
1. Paste your Apify API token and target store domains in node **`1. Configure Store Domains & Token`**.
2. Click **Test workflow** and route `TIER_1_AGENCY_FIT` leads directly to Google Sheets, Clay, Instantly, or Smartlead.
```
