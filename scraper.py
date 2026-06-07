"""Lightweight CLI wrapper to run the package scraper in `scraper/`.

Use this instead of the old Scrapy-based spider. It reads `sites.json`
from the project root or `source/sites.json` and calls
`scraper.scraper_main.scrape()` for each site.
"""
import json
import os
import sys
from pathlib import Path

try:
    # package-relative import to run the modular scraper
    from scraper.scraper_main import scrape
except Exception as e:
    print("Failed to import scraper package. Make sure you're running from project root and the package is installed or the path is correct.")
    raise


def load_sites():
    candidate = Path("sites.json")
    if not candidate.exists():
        candidate = Path("source") / "sites.json"
    if not candidate.exists():
        return []
    try:
        with open(candidate, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("website", []) or data.get("websites", []) or []
    except Exception:
        return []


def main(argv=None):
    argv = argv or sys.argv[1:]
    sites = load_sites()
    if not sites:
        print("No sites found in sites.json or source/sites.json")
        return 1

    max_pages = 200
    if argv:
        try:
            max_pages = int(argv[0])
        except Exception:
            pass

    for url in sites:
        print(f"Scraping {url} (max_pages={max_pages})")
        try:
            scrape(url, max_pages=max_pages)
        except Exception as e:
            print(f"Error scraping {url}: {e}")

    print("Scraping complete. Results are in scraper/output/extracted.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())