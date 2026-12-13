# Clay.com `HTTP API` Enrichment Column Setup Guide ($0 Clay Credit Markup)

Stop burning **2–5 Clay credits per row** on rigid native waterfall wrappers or 7-ATS-only job scrapers that miss 75% of companies using Workday, BambooHR, or native career pages.

By calling `jun-labs` Apify synchronous REST endpoints directly inside Clay's built-in **`HTTP API`** column, you pay **$0 Clay credit markup** and less than **$0.005 per company** across all three live buying-intent signals (covered by Apify's free **$5/month** starter credit).

---

## Prerequisite (One-Time Setup)

1. Copy your Apify API Token from [Apify Console -> Integrations](https://console.apify.com/settings/integrations).
2. In your Clay table, make sure you have a clean corporate domain column (e.g. `Domain` -> `klaviyo.com`).
3. For every `HTTP API` column below, add a **Run Settings -> Conditional Run Formula** so empty rows never trigger an HTTP call:
   ```javascript
   !!{{Domain}}
   ```

---

## Column 1: LinkedIn Hiring Velocity, Exact Employee Count & Verified LinkedIn URL
**Cost**: `$0.00149` / company (`$1.49 / 1,000` — Bronze/Silver/Gold Apify Store discounts up to **30% off**)

Unlike Greenhouse/Lever/Ashby-only scrapers, this checks **100% of companies hiring on LinkedIn** without cookies and resolves the exact numeric `companyEmployeeCount` + canonical `companyLinkedInUrl` (`https://www.linkedin.com/company/<slug>`) for downstream ad checks.

- **Enrichment Type**: `HTTP API`
- **Method**: `POST`
- **Endpoint**:
  ```text
  https://api.apify.com/v2/acts/jun-labs~linkedin-jobs-scraper/run-sync-get-dataset-items
  ```
- **Headers**:
  - `Authorization`: `Bearer YOUR_APIFY_API_TOKEN`
  - `Content-Type`: `application/json`
- **Body**:
  ```json
  {
    "mode": "company_hiring_check",
    "companies": ["/Domain"],
    "intentRoleKeywords": ["RevOps", "Growth", "Demand Gen", "Account Executive", "Data Engineer"],
    "enrichCompany": true,
    "emitInactiveCompanies": true,
    "maxResults": 1
  }
  ```
  *(Note: In Clay's Body editor, type `/` and select your `Domain` column pill inside the quotes so it serializes as `["klaviyo.com"]`.)*

- **Recommended Output Fields to Map in Clay**:
  - `[0].isHiring` -> `Is Hiring (LinkedIn)`
  - `[0].totalActiveJobs` -> `Open Roles`
  - `[0].matchedIntentJobsCount` -> `Matched ICP Roles`
  - `[0].matchedIntentJobTitles` -> `ICP Job Titles`
  - `[0].companyEmployeeCount` -> `Exact Headcount`
  - `[0].hiringVelocityPct` -> `Hiring Velocity %`
  - `[0].companyLinkedInUrl` -> `Verified LinkedIn URL` *(feed directly into Column 3!)*
  - `[0].detectedTechStack` -> `JD Tech Stack`

---

## Column 2: Google Ads Transparency Paid Spend Check (Search, YouTube & Shopping)
**Cost**: `$0.00159` / domain (`$1.59 / 1,000`)

Uses strict exact-domain binding (`exactDomainMatch: true`) against Google Ads Transparency Center RPCs so local businesses with similar brand names never pollute your B2B table.

- **Enrichment Type**: `HTTP API`
- **Method**: `POST`
- **Endpoint**:
  ```text
  https://api.apify.com/v2/acts/jun-labs~google-ads-transparency-scraper/run-sync-get-dataset-items
  ```
- **Headers**:
  - `Authorization`: `Bearer YOUR_APIFY_API_TOKEN`
  - `Content-Type`: `application/json`
- **Conditional Run Formula** *(Optional Cost-Saver Waterfall: only check ad spend for companies with >= 10 employees)*:
  ```javascript
  !!{{Domain}} && ({{Exact Headcount}} >= 10 || !{{Exact Headcount}})
  ```
- **Body**:
  ```json
  {
    "mode": "domain_ad_check",
    "domains": ["/Domain"],
    "region": "anywhere",
    "exactDomainMatch": true,
    "emitInactiveTargets": true,
    "maxResults": 1
  }
  ```
- **Recommended Output Fields to Map in Clay**:
  - `[0].isAdvertising` -> `Running Google Ads`
  - `[0].estimatedTotalAdsRange` -> `Google Ads Volume`
  - `[0].activeFormats` -> `Google Ad Formats`
  - `[0].videoAdsCount` -> `YouTube Video Ads`
  - `[0].sampleHeadlines[0]` -> `Latest Google Ad Headline`
  - `[0].advertiserLegalName` -> `Verified Payer Legal Entity`

---

## Column 3: LinkedIn Ad Library Paid Social, Thought Leader Ads & Agency Payer Check
**Cost**: `$0.00179` / company (`$1.79 / 1,000` — or **`$0.00` for 0-ad companies** when `emitInactiveCompanies: false`!)

Pass the **`Verified LinkedIn URL`** resolved by Column 1 (`https://www.linkedin.com/company/...`) so the scraper locks onto the exact numeric LinkedIn `companyId`, eliminating partner-agency name collisions.

- **Enrichment Type**: `HTTP API`
- **Method**: `POST`
- **Endpoint**:
  ```text
  https://api.apify.com/v2/acts/jun-labs~linkedin-ad-library-scraper/run-sync-get-dataset-items
  ```
- **Headers**:
  - `Authorization`: `Bearer YOUR_APIFY_API_TOKEN`
  - `Content-Type`: `application/json`
- **Conditional Run Formula**:
  ```javascript
  !!{{Verified LinkedIn URL}}
  ```
- **Body**:
  ```json
  {
    "mode": "company_ad_check",
    "advertisers": ["/Verified LinkedIn URL"],
    "dateOption": "last-30-days",
    "includeDetails": true,
    "emitInactiveCompanies": true,
    "maxResults": 1
  }
  ```
- **Recommended Output Fields to Map in Clay**:
  - `[0].isAdvertising` -> `Running LinkedIn Ads`
  - `[0].sampledAdsCount` -> `Recent LinkedIn Ads (Sampled)`
  - `[0].thoughtLeaderAdsCount` -> `Executive Thought Leader Ads`
  - `[0].paidForByEntities[0]` -> `Ad Agency / Payer Entity`
  - `[0].sampleHeadlines[0]` -> `Latest LinkedIn Ad Copy Hook`

---

## Column 4 (For DTC / E-Commerce Agencies): Shopify & Headless Store Lead Enrichment
**Cost**: `$0.00149` / store (`$1.49 / 1,000`)

Works on both classic `/products.json` storefronts AND custom Headless / Hydrogen / Next.js Shopify brands (like `gymshark.com`).

- **Endpoint**:
  ```text
  https://api.apify.com/v2/acts/jun-labs~shopify-products-and-leads-scraper/run-sync-get-dataset-items
  ```
- **Body**:
  ```json
  {
    "mode": "store_leads",
    "stores": ["/Domain"],
    "deepContactCrawl": true,
    "enableHeadlessFallback": true,
    "maxResults": 1
  }
  ```
- **Recommended Output Fields to Map in Clay**:
  - `[0].isShopify` -> `Is Shopify`
  - `[0].isHeadlessShopify` -> `Is Headless Build`
  - `[0].primaryEmail` -> `Merchant Email`
  - `[0].publishedProductsCount` -> `Catalog SKU Count`
  - `[0].installedAppsAndPixels` -> `Installed Pixels (Klaviyo/Meta/TikTok)`
  - `[0].catalogPriceStats.avgPrice` -> `Average Product Price`
