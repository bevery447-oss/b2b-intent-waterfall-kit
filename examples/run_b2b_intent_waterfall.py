#!/usr/bin/env python3
"""Zero-dependency B2B Triple-Signal Buying-Intent Waterfall CLI.

Enriches a list of B2B company domains across three live public spend & growth signals:
  1. LinkedIn Jobs, Verified Domain & Exact Employee Headcount (jun-labs/linkedin-jobs-scraper)
  2. Google Ads Transparency Center Paid Spend (jun-labs/google-ads-transparency-scraper)
  3. LinkedIn Ad Library Paid Social & Agency Payer (jun-labs/linkedin-ad-library-scraper)

Usage:
  # Instant offline demo (0 API calls, previews 0-100 scoring & CSV output)
  python examples/run_b2b_intent_waterfall.py --dry-run

  # Live enrichment using your Apify API token ($5/mo free credit covers ~1,000 companies)
  export APIFY_API_TOKEN="apify_api_..."
  python examples/run_b2b_intent_waterfall.py --domains klaviyo.com linear.app monday.com --out leads.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import urllib.error
import urllib.request
from typing import Any

APIFY_SYNC_BASE = "https://api.apify.com/v2/acts"


def normalize_domain(raw: str) -> str:
    val = (raw or "").strip().lower()
    for prefix in ("https://", "http://"):
        if val.startswith(prefix):
            val = val[len(prefix) :]
    if val.startswith("www."):
        val = val[4:]
    return val.split("/")[0].strip()


def normalize_url(raw: str | None) -> str:
    return (raw or "").strip().lower().rstrip("/")


def call_apify_sync(actor_tilde_id: str, token: str, payload: dict[str, Any], timeout_s: int = 180) -> list[dict[str, Any]]:
    url = f"{APIFY_SYNC_BASE}/{actor_tilde_id}/run-sync-get-dataset-items"
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "b2b-intent-waterfall-kit/1.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            raw_text = resp.read().decode("utf-8")
            parsed = json.loads(raw_text)
            return parsed if isinstance(parsed, list) else []
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")[:400]
        raise RuntimeError(f"Apify HTTP {exc.code} on {actor_tilde_id}: {err_body}") from exc


def build_dry_run_fixtures(domains: list[str]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    hiring_rows = []
    google_rows = []
    linkedin_ad_rows = []
    for idx, d in enumerate(domains):
        brand = d.split(".")[0].capitalize()
        slug = d.split(".")[0].lower()
        is_hot = idx == 0
        is_warm = idx == 1
        hiring_rows.append(
            {
                "recordType": "company_hiring_summary",
                "queryTarget": d,
                "companyName": brand,
                "companyDomain": d,
                "companyLinkedInUrl": f"https://www.linkedin.com/company/{slug}",
                "companyId": str(700000 + idx),
                "companyEmployeeCount": 1850 if is_hot else (140 if is_warm else 32),
                "companyIndustry": "Software Development",
                "companyHeadquarters": "Boston, MA" if is_hot else "San Francisco, CA",
                "isHiring": is_hot or is_warm,
                "totalActiveJobs": 42 if is_hot else (8 if is_warm else 0),
                "matchedIntentJobsCount": 5 if is_hot else (2 if is_warm else 0),
                "matchedIntentJobTitles": ["Senior RevOps Manager", "Growth Marketing Lead"] if is_hot else (["Product Growth Engineer"] if is_warm else []),
                "hiringVelocityPct": 5.7 if is_hot else (2.3 if is_warm else 0.0),
                "topHiringDepartments": ["Engineering", "Marketing", "Sales"] if is_hot else ["Engineering"],
                "detectedTechStack": ["Snowflake", "dbt", "HubSpot"] if is_hot else ["TypeScript", "Postgres"],
            }
        )
        google_rows.append(
            {
                "recordType": "domain_ad_summary",
                "queryTarget": d,
                "normalizedDomain": d,
                "advertiserName": f"{brand} Inc.",
                "isAdvertising": is_hot or is_warm,
                "estimatedTotalAdsRange": "200-400" if is_hot else ("15-30" if is_warm else "0"),
                "sampledAdsCount": 25 if is_hot else (12 if is_warm else 0),
                "videoAdsCount": 6 if is_hot else 0,
                "activeFormats": ["TEXT", "IMAGE", "VIDEO"] if is_hot else (["TEXT"] if is_warm else []),
                "sampleHeadlines": [f"{brand} B2B Revenue Platform — Book a Demo"] if (is_hot or is_warm) else [],
            }
        )
        linkedin_ad_rows.append(
            {
                "recordType": "company_ad_summary",
                "queryTarget": f"https://www.linkedin.com/company/{slug}",
                "advertiserName": brand,
                "advertiserCompanyId": str(700000 + idx),
                "advertiserUrl": f"https://www.linkedin.com/company/{slug}",
                "isAdvertising": is_hot,
                "sampledAdsCount": 24 if is_hot else 0,
                "hasMoreAds": is_hot,
                "thoughtLeaderAdsCount": 4 if is_hot else 0,
                "paidForByEntities": [f"{brand} Inc."] if is_hot else [],
                "sampleHeadlines": [f"How {brand} cuts CAC by 34%"] if is_hot else [],
            }
        )
    return hiring_rows, google_rows, linkedin_ad_rows


def score_companies(
    domains: list[str],
    hiring_rows: list[dict[str, Any]],
    google_rows: list[dict[str, Any]],
    linkedin_ad_rows: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    hiring_map: dict[str, dict[str, Any]] = {}
    for row in hiring_rows:
        for key in (row.get("companyDomain"), row.get("queryTarget")):
            nd = normalize_domain(str(key or ""))
            if nd:
                hiring_map[nd] = row

    google_map: dict[str, dict[str, Any]] = {}
    for row in google_rows:
        for key in (row.get("normalizedDomain"), row.get("queryTarget")):
            nd = normalize_domain(str(key or ""))
            if nd:
                google_map[nd] = row

    li_map: dict[str, dict[str, Any]] = {}
    for row in linkedin_ad_rows:
        if row.get("queryTarget"):
            li_map[normalize_url(str(row["queryTarget"]))] = row
        if row.get("advertiserUrl"):
            li_map[normalize_url(str(row["advertiserUrl"]))] = row
        if row.get("advertiserName"):
            li_map[normalize_url(str(row["advertiserName"]))] = row
        if row.get("advertiserCompanyId"):
            li_map[str(row["advertiserCompanyId"])] = row
        for ld in row.get("topLandingDomains") or []:
            nd = normalize_domain(str(ld))
            if nd and nd not in li_map:
                li_map[nd] = row

    scored: list[dict[str, Any]] = []
    for domain in domains:
        h = hiring_map.get(domain, {})
        g = google_map.get(domain, {})
        li = (
            (li_map.get(normalize_url(h.get("companyLinkedInUrl"))) if h.get("companyLinkedInUrl") else None)
            or (li_map.get(str(h.get("companyId"))) if h.get("companyId") else None)
            or (li_map.get(normalize_url(h.get("companyName"))) if h.get("companyName") else None)
            or li_map.get(domain)
            or {}
        )

        score = 0
        signals: list[str] = []

        active_jobs = int(h.get("totalActiveJobs") or 0)
        matched_jobs = int(h.get("matchedIntentJobsCount") or 0)
        velocity_pct = float(h.get("hiringVelocityPct") or 0.0)
        headcount = h.get("companyEmployeeCount")

        if h.get("isHiring") and active_jobs > 0:
            score += min(20, 10 + active_jobs // 3)
            signals.append(f"Hiring {active_jobs} roles")
        if matched_jobs > 0:
            score += min(25, 15 + matched_jobs * 3)
            signals.append(f"{matched_jobs} ICP roles")
        if velocity_pct >= 5.0:
            score += 10
            signals.append(f"{velocity_pct:.1f}% hiring velocity")

        g_active = bool(g.get("isAdvertising"))
        if g_active:
            score += 20
            if int(g.get("videoAdsCount") or 0) > 0:
                score += 5
            signals.append(f"Google Ads ({g.get('estimatedTotalAdsRange') or g.get('sampledAdsCount')})")

        li_active = bool(li.get("isAdvertising"))
        li_sampled = int(li.get("sampledAdsCount") or 0)
        li_tl = int(li.get("thoughtLeaderAdsCount") or 0)
        if li_active:
            score += 15
            if li_tl > 0:
                score += 5
            signals.append(f"LinkedIn Ads ({li_sampled}{'+' if li.get('hasMoreAds') else ''})")

        score = min(100, score)
        tier = "HOT_TIER_1" if score >= 65 else ("WARM_TIER_2" if score >= 35 else "COLD_TIER_3")
        company_name = h.get("companyName") or g.get("advertiserName") or li.get("advertiserName") or domain

        hook_parts: list[str] = []
        intent_titles = h.get("matchedIntentJobTitles") or []
        if matched_jobs > 0 and intent_titles:
            hook_parts.append(f"saw {company_name} is hiring {matched_jobs} key roles including {intent_titles[0]}")
        elif active_jobs > 0:
            hook_parts.append(f"noticed {company_name} has {active_jobs} open roles on LinkedIn")
        if g_active and li_active:
            hook_parts.append("while scaling paid acquisition across both Google Ads and LinkedIn")
        elif g_active:
            hook_parts.append("while running active Google Ads campaigns")
        elif li_active:
            hook_parts.append("while running active LinkedIn sponsored campaigns")

        icebreaker = (
            f"Hi {{{{firstName}}}} — {' '.join(hook_parts)}."
            if hook_parts
            else f"Hi {{{{firstName}}}} — checked {company_name} ({domain}) and wanted to connect."
        )

        scored.append(
            {
                "domain": domain,
                "companyName": company_name,
                "intentScore": score,
                "intentTier": tier,
                "exactEmployeeCount": headcount,
                "totalActiveJobs": active_jobs,
                "matchedIntentJobsCount": matched_jobs,
                "isRunningGoogleAds": g_active,
                "googleAdsRange": g.get("estimatedTotalAdsRange"),
                "isRunningLinkedInAds": li_active,
                "linkedInSampledAdsCount": li_sampled,
                "linkedInPayer": (li.get("paidForByEntities") or [None])[0],
                "detectedTechStack": ", ".join(h.get("detectedTechStack") or []),
                "signalsSummary": " | ".join(signals) if signals else "None",
                "outreachIcebreaker": icebreaker,
            }
        )

    scored.sort(key=lambda r: int(r["intentScore"]), reverse=True)
    return scored


def main() -> int:
    parser = argparse.ArgumentParser(description="B2B Triple-Signal Buying-Intent Waterfall CLI")
    parser.add_argument(
        "--domains",
        nargs="+",
        default=["klaviyo.com", "linear.app", "monday.com"],
        help="Target B2B corporate domains to enrich and score",
    )
    parser.add_argument(
        "--intent-keywords",
        nargs="+",
        default=["RevOps", "Growth", "Demand Generation", "Account Executive", "Data Engineer"],
        help="Target buyer role keywords for hiring-intent matching",
    )
    parser.add_argument("--token", default=os.environ.get("APIFY_API_TOKEN", ""), help="Apify API token (or set APIFY_API_TOKEN)")
    parser.add_argument("--dry-run", action="store_true", help="Run offline simulation without making live API calls")
    parser.add_argument("--out", default="", help="Optional CSV output path (e.g. scored_leads.csv)")
    args = parser.parse_args()

    clean_domains = []
    for d in args.domains:
        nd = normalize_domain(d)
        if nd and nd not in clean_domains:
            clean_domains.append(nd)

    if not clean_domains:
        print("Error: No valid domains provided.", file=sys.stderr)
        return 1

    if args.dry_run:
        print(f"[DRY-RUN] Simulating Triple-Signal Waterfall for {len(clean_domains)} companies...")
        hiring_rows, google_rows, linkedin_ad_rows = build_dry_run_fixtures(clean_domains)
    else:
        token = args.token.strip()
        if not token:
            print(
                "Error: Missing Apify API token. Pass --token YOUR_TOKEN, set APIFY_API_TOKEN, or pass --dry-run.",
                file=sys.stderr,
            )
            return 1

        print(f"[1/3] Checking LinkedIn Hiring, Verified URLs & Exact Headcount for {len(clean_domains)} domains...")
        hiring_rows = call_apify_sync(
            "jun-labs~linkedin-jobs-scraper",
            token,
            {
                "mode": "company_hiring_check",
                "companies": clean_domains,
                "intentRoleKeywords": args.intent_keywords,
                "enrichCompany": True,
                "emitInactiveCompanies": True,
                "maxResults": len(clean_domains),
            },
        )

        li_targets = []
        for row in hiring_rows:
            target = row.get("companyLinkedInUrl") or row.get("companyName") or row.get("queryTarget")
            if target and target not in li_targets:
                li_targets.append(target)
        if not li_targets:
            li_targets = clean_domains

        print(f"[2/3] Checking Google Ads Transparency Paid Spend for {len(clean_domains)} domains...")
        google_rows = call_apify_sync(
            "jun-labs~google-ads-transparency-scraper",
            token,
            {
                "mode": "domain_ad_check",
                "domains": clean_domains,
                "region": "anywhere",
                "exactDomainMatch": True,
                "emitInactiveTargets": True,
                "maxResults": len(clean_domains),
            },
        )

        print(f"[3/3] Checking LinkedIn Ad Library & Agency Payers for {len(li_targets)} companies...")
        linkedin_ad_rows = call_apify_sync(
            "jun-labs~linkedin-ad-library-scraper",
            token,
            {
                "mode": "company_ad_check",
                "advertisers": li_targets,
                "dateOption": "last-30-days",
                "includeDetails": True,
                "emitInactiveCompanies": True,
                "maxResults": len(li_targets),
            },
        )

    scored = score_companies(clean_domains, hiring_rows, google_rows, linkedin_ad_rows)

    print("\n=== Scored B2B Buying-Intent Leaderboard ===")
    for row in scored:
        print(
            f"  [{row['intentScore']:3d}/100 | {row['intentTier']:11s}] {row['companyName']} ({row['domain']}) "
            f"-> Employees: {row['exactEmployeeCount'] or 'N/A'} | Signals: {row['signalsSummary']}"
        )
        print(f"      Hook: {row['outreachIcebreaker']}")

    if args.out:
        fieldnames = list(scored[0].keys())
        with open(args.out, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(scored)
        print(f"\nSaved {len(scored)} scored records to {args.out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
