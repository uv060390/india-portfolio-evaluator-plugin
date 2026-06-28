#!/usr/bin/env python3
"""
Authenticated fetch helper for the portfolio-evaluator's OPTIONAL paid platforms
(Value Research, Trendlyne), used to refresh fund/holding valuations & signals.

The india-portfolio-evaluator agent values holdings primarily on FREE sources (NSE/BSE, AMFI,
IBJA, RBI) which need NO login and are handled by the agent directly. This helper exists only
for paid platforms a user has chosen to configure.

Reads credentials from the ENVIRONMENT only (IPE_USER, IPE_PASS, IPE_LOGIN_URL) — never from argv —
logs in with Playwright, scrapes the requested target, and prints a single JSON object to stdout.
The password is never printed, logged, or written anywhere.

One-time setup on the Windows machine:
    pip install playwright
    python -m playwright install chromium

IMPORTANT — selectors change:
  Login-form selectors drift over time. The PLATFORMS map ships best-effort selectors marked
  '# VERIFY'. Confirm each once in your browser's dev tools and adjust. This script hardcodes
  NO real account data and makes NO guarantee the default selectors are current.

Contract: stdout is ALWAYS one JSON object:
    {"ok": true,  "data": {...}}      on success
    {"ok": false, "error": "..."}     on any failure
"""
import argparse
import json
import os
import sys

# Per-platform login configuration. VERIFY each selector once against the live site.
PLATFORMS = {
    "valueresearch": {
        "login_url":     "https://www.valueresearchonline.com/login/",   # VERIFY
        "user_sel":      "input[name='email']",                          # VERIFY
        "pass_sel":      "input[name='password']",                       # VERIFY
        "submit_sel":    "button[type='submit']",                        # VERIFY
        "logged_in_sel": "a[href*='logout']",                            # VERIFY
        "target_url":    "https://www.valueresearchonline.com/funds/{query}/",  # VERIFY pattern
    },
    "trendlyne": {
        "login_url":     "https://trendlyne.com/login/",                 # VERIFY
        "user_sel":      "input[name='username']",                       # VERIFY
        "pass_sel":      "input[name='password']",                       # VERIFY
        "submit_sel":    "button[type='submit']",                        # VERIFY
        "logged_in_sel": "a[href*='logout']",                            # VERIFY
        "target_url":    "https://trendlyne.com/equity/{query}/",        # VERIFY pattern
    },
}


def emit(obj, code=0):
    """Print exactly one JSON object to stdout and exit."""
    print(json.dumps(obj, ensure_ascii=False), flush=True)
    sys.exit(code)


def main():
    ap = argparse.ArgumentParser(description="Authenticated portfolio-evaluator fetcher (data only).")
    ap.add_argument("--platform", required=True, help="valueresearch | trendlyne")
    ap.add_argument("--query", required=True, help="fund slug / ticker to look up")
    ap.add_argument("--headful", action="store_true", help="show the browser (debugging only)")
    args = ap.parse_args()

    cfg = PLATFORMS.get(args.platform.lower())
    if not cfg:
        emit({"ok": False, "error": f"unknown platform '{args.platform}'"}, 2)

    user = os.environ.get("IPE_USER")
    pwd = os.environ.get("IPE_PASS")
    login_url = os.environ.get("IPE_LOGIN_URL") or cfg["login_url"]
    if not user or not pwd:
        emit({"ok": False, "error": "missing IPE_USER / IPE_PASS in environment"}, 2)

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        emit({"ok": False, "error": "playwright not installed — run: pip install playwright && python -m playwright install chromium"}, 3)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not args.headful)
        context = browser.new_context()
        page = context.new_page()

        # --- Login ---
        try:
            page.goto(login_url, wait_until="domcontentloaded", timeout=45000)
            page.fill(cfg["user_sel"], user)
            page.fill(cfg["pass_sel"], pwd)
            page.click(cfg["submit_sel"])
            page.wait_for_selector(cfg["logged_in_sel"], timeout=30000)
        except Exception as e:
            browser.close()
            # Note: never include `pwd` in the error.
            emit({"ok": False, "error": f"login failed for {args.platform}: {type(e).__name__}: {e}"}, 4)

        # --- Extract ---
        # Generic scaffold: navigate to the target page and return raw text + title.
        # Refine to pull the NAV / holding value / rating fields you need for valuation.
        try:
            target = cfg["target_url"].format(query=args.query)
            page.goto(target, wait_until="domcontentloaded", timeout=45000)
            page.wait_for_timeout(1500)
            data = {
                "platform": args.platform,
                "query": args.query,
                "target_url": target,
                "page_title": page.title(),
                "raw_text": page.inner_text("body")[:8000],  # cap so the agent isn't flooded
                "note": "scaffold extraction — refine to pull NAV / value / rating for valuation",
            }
        except Exception as e:
            data = {"platform": args.platform, "query": args.query, "extract_error": f"{type(e).__name__}: {e}"}
        finally:
            browser.close()

    emit({"ok": True, "data": data})


if __name__ == "__main__":
    main()
