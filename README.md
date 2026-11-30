# BrandKitScale (my_crab) — YouTube Channel Discovery & Google Sheets Tracker

> **Note:** This project previously had no README. The description below is inferred directly from the source code. No features, metrics, or screenshots have been invented.

## Purpose

A Python automation tool that searches YouTube for channels matching specified niches, filters them by subscriber count and recent activity, and logs results to a Google Sheets workbook. Designed for influencer/brand outreach workflows where you need to discover and qualify YouTube creators in specific verticals.

## What It Actually Does

1. **Reads niches** from a Google Sheet (worksheet "Obory" - column A)
2. **Searches YouTube** for channels matching each niche (via Playwright browser automation)
3. **Filters channels**:
   - Must have >= 1,000 subscribers
   - Must have recent video activity (within ~2 months)
   - First video must have >= 200 views
   - Channel name/description must contain niche keywords
4. **Writes results** to two worksheets in the same Google Sheet:
   - "Influenceri" - qualified channel URLs
   - "Ignored" - rejected channels with reason (low subs, no activity, irrelevant, etc.)
5. **Tracks progress** by marking processed niches as "OK" in the source worksheet

## Tech Stack

- **Language**: Python 3.x
- **Browser Automation**: [Playwright](https://playwright.dev/python/) (Chromium, headless or headed)
- **Google Sheets API**: [gspread](https://github.com/burnash/gspread) with service account auth
- **Stdlib only otherwise**: import time, sys

## Project Structure

```
BrandKitScale/
├── youtube_scraper.py      # Main entry point — orchestration + scraping logic
├── debug_youtube.py        # Dev utility: tests YouTube search/selector flow for one niche
├── debug_sheets.py         # Dev utility: verifies Google Sheets read/write/delete
├── test_youtube.py         # Dev utility: quick smoke test of channel selector parsing
├── test_sheets.py          # Dev utility: lists worksheets and niche count
├── check_progress.py       # Dev utility: prints summary stats (OK count, found/ignored totals)
├── clear_ignored.py        # Dev utility: wipes the "Ignored" worksheet (keeps header)
├── .gitignore              # Excludes __pycache__, .vscode, credentials.json
└── credentials.json        # (gitignored) Google service account key — REQUIRED at runtime
```

## Setup

1. **Python 3.8+** installed
2. **Google Cloud Project** with:
   - Google Sheets API enabled
   - Google Drive API enabled
   - Service account created, key downloaded as credentials.json (place in repo root)
   - Service account email granted **Editor** access to the target Google Sheet
3. **Target Google Sheet** named exactly "Obory+Influ" with three worksheets:
   - Worksheet 0 (index 0): "Obory" - column A = niche names; column B = "OK" when done
   - Worksheet 1 (index 1): "Influenceri" - receives qualified channel URLs (append-only)
   - Worksheet named "Ignored" - receives rejected channels [URL, reason] (append-only)
4. Install dependencies:
   ```bash
   pip install gspread playwright
   playwright install chromium
   ```

> **No requirements.txt exists in this repo.** The two third-party dependencies are gspread and playwright. If you add a requirements.txt, pin versions you have tested.

## Running

```bash
# Main scraper (headed browser by default - see line 88 in youtube_scraper.py)
python youtube_scraper.py

# Development utilities
python debug_youtube.py       # Tests YouTube search flow for "Construction"
python debug_sheets.py        # Tests full Sheets read/write/delete cycle
python test_youtube.py        # Quick selector smoke test for "fitness"
python test_sheets.py         # Lists worksheets and niche count
python check_progress.py      # Prints progress summary (OK count, totals)
python clear_ignored.py       # Clears "Ignored" sheet, writes header row
```

## Configuration Notes

- **Browser mode**: youtube_scraper.py launches Chromium **headed** (headless=False, line 88). Change to headless=True for server/CI runs.
- **Rate limits**: Sleeps are hardcoded (2-3s between pages, 2s after each niche). Adjust in scrape_youtube() if needed.
- **Search params**: YouTube search URL uses sp=EgIQAg%253D%253D (channel filter), hl=en, gl=US. Modify in scrape_youtube() line 91.
- **Thresholds** (in youtube_scraper.py):
  - Min subscribers: 1,000 (line 117)
  - Min views on latest video: 200 (line 74)
  - Recency window: ~2 months (function is_recent_enough, lines 29-35)
  - Max channels per niche: 500 (line 97)
  - Max runtime per niche: 30 minutes (line 97)

## Limitations & Known Gaps

- No requirements.txt or pyproject.toml - dependency versions unrecorded
- No unit tests (the `test_*.py` files are manual smoke tests, not automated)
- No logging library - uses print() statements
- No CLI argument parsing - all config is hardcoded in youtube_scraper.py
- Service account key (credentials.json) must be manually placed; not managed by the tool
- Google Sheet name ("Obory+Influ") and worksheet names are hardcoded
- Czech-language strings in output/logic (e.g., "OK", "Nerelevantní", "Málo subs")
- No error recovery / checkpointing beyond the "OK" column in the source sheet

## License

No license file present. Treat as proprietary / internal tooling until a license is added.
