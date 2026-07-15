# Book Catalog Scraper

A clean, production-style web scraper that extracts a full product catalog and
exports it to **CSV** and **Excel**. Built as a demonstration of the scraping
pipeline I use for client work: pagination, HTML parsing, data cleaning,
rate-limiting, retries, and multi-format export.

Target site: [books.toscrape.com](https://books.toscrape.com/) — a public
sandbox built specifically for scraping practice, so this demo is 100% within
the site's terms.

## What it does

- Crawls **all 50 catalog pages** (1,000 products) following the "next" links
- Extracts for each item: title, price, star rating, stock status,
  availability text, product URL, and image URL
- Cleans and normalizes the data (prices as floats, ratings as integers 1–5,
  stock as a boolean)
- Exports to `books.csv` (Excel-safe UTF-8) **and** `books.xlsx` with
  auto-sized columns
- Polite by default: 0.5s delay between requests, a real User-Agent, and
  automatic retry with backoff on transient errors

## Run it

```bash
pip install -r requirements.txt
python scraper.py                # full catalog -> books.csv + books.xlsx
python scraper.py --limit 100    # quick 100-item test run
```

## Sample output

| title | price_gbp | rating | in_stock | product_url |
|-------|-----------|--------|----------|-------------|
| A Light in the Attic | 51.77 | 3 | True | .../a-light-in-the-attic_1000/index.html |
| Tipping the Velvet | 53.74 | 1 | True | .../tipping-the-velvet_999/index.html |

```
2026-07-15 10:00:01  INFO  Scraped 1000 books in 31.2s
2026-07-15 10:00:01  INFO  Average price: £35.07 | In stock: 1000/1000
```

## How this maps to real client work

The same structure handles the jobs clients actually post:

- **Swap the target** — point it at any e-commerce, directory, or listing site
- **Dynamic pages / JavaScript** — drop in Playwright where a site renders
  content client-side (this version uses `requests` since the target is static)
- **Logins & anti-bot** — add session handling and headers per the site's rules
- **Scheduling** — wrap it in a cron job / Task Scheduler for daily fresh data
- **Delivery** — export straight to Google Sheets, a database, or an API

## Tech

Python · requests · BeautifulSoup · openpyxl
