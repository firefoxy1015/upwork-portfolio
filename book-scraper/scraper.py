"""
Book catalog scraper - portfolio demo.

Scrapes the full product catalog from books.toscrape.com (a public sandbox
site built for scraping practice) and exports clean, structured data to
CSV and Excel.

Demonstrates: pagination handling, HTML parsing, data cleaning/normalization,
polite rate-limiting, retry logic, and multi-format export - the same
pipeline used for real client scraping jobs.

Usage:
    pip install -r requirements.txt
    python scraper.py                # scrape everything -> books.csv, books.xlsx
    python scraper.py --limit 100    # scrape first 100 books (quick test)
"""

from __future__ import annotations

import argparse
import csv
import logging
import time
from dataclasses import dataclass, asdict, fields
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
CATALOGUE_URL = urljoin(BASE_URL, "catalogue/page-1.html")
REQUEST_DELAY = 0.5  # seconds between requests - be polite to the server
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) portfolio-demo-scraper "
        "(contact: your-email@example.com)"
    )
}

RATING_WORDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s  %(levelname)s  %(message)s"
)
log = logging.getLogger("scraper")


@dataclass
class Book:
    title: str
    price_gbp: float
    rating: int
    in_stock: bool
    availability: str
    product_url: str
    image_url: str


def make_session() -> requests.Session:
    session = requests.Session()
    session.headers.update(HEADERS)
    return session


def get_soup(session: requests.Session, url: str, retries: int = 3) -> BeautifulSoup:
    """Fetch a URL and return parsed HTML, retrying on transient failures."""
    for attempt in range(1, retries + 1):
        try:
            resp = session.get(url, timeout=20)
            resp.raise_for_status()
            resp.encoding = "utf-8"
            return BeautifulSoup(resp.text, "html.parser")
        except requests.RequestException as exc:
            log.warning("Request failed (%s/%s) for %s: %s", attempt, retries, url, exc)
            time.sleep(2 * attempt)
    raise RuntimeError(f"Giving up on {url} after {retries} attempts")


def parse_price(raw: str) -> float:
    # raw looks like "£51.77"
    return float(raw.strip().lstrip("£"))


def parse_book(article, page_url: str) -> Book:
    title_el = article.select_one("h3 a")
    title = title_el["title"].strip()
    product_url = urljoin(page_url, title_el["href"])

    price = parse_price(article.select_one(".price_color").get_text())

    rating_class = article.select_one("p.star-rating")["class"]
    rating_word = next((c for c in rating_class if c != "star-rating"), "Zero")
    rating = RATING_WORDS.get(rating_word, 0)

    availability = article.select_one(".availability").get_text(strip=True)
    in_stock = "in stock" in availability.lower()

    image_url = urljoin(page_url, article.select_one("img")["src"])

    return Book(title, price, rating, in_stock, availability, product_url, image_url)


def scrape(limit: int | None = None) -> list[Book]:
    session = make_session()
    books: list[Book] = []
    page_url = CATALOGUE_URL
    page_num = 0

    while page_url:
        page_num += 1
        log.info("Scraping page %s: %s", page_num, page_url)
        soup = get_soup(session, page_url)

        for article in soup.select("article.product_pod"):
            books.append(parse_book(article, page_url))
            if limit and len(books) >= limit:
                log.info("Reached limit of %s books", limit)
                return books

        next_link = soup.select_one("li.next a")
        page_url = urljoin(page_url, next_link["href"]) if next_link else None
        time.sleep(REQUEST_DELAY)

    return books


def export_csv(books: list[Book], path: str = "books.csv") -> None:
    headers = [f.name for f in fields(Book)]
    # utf-8-sig so Excel opens it without mangling special characters
    with open(path, "w", newline="", encoding="utf-8-sig") as fp:
        writer = csv.DictWriter(fp, fieldnames=headers)
        writer.writeheader()
        for book in books:
            writer.writerow(asdict(book))
    log.info("Wrote %s rows to %s", len(books), path)


def export_excel(books: list[Book], path: str = "books.xlsx") -> None:
    try:
        from openpyxl import Workbook
    except ImportError:
        log.warning("openpyxl not installed - skipping Excel export")
        return
    wb = Workbook()
    ws = wb.active
    ws.title = "Books"
    headers = [f.name for f in fields(Book)]
    ws.append(headers)
    for book in books:
        row = asdict(book)
        ws.append([row[h] for h in headers])
    for col in ws.columns:
        width = max(len(str(c.value)) for c in col) + 2
        ws.column_dimensions[col[0].column_letter].width = min(width, 60)
    wb.save(path)
    log.info("Wrote %s rows to %s", len(books), path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Scrape books.toscrape.com")
    parser.add_argument("--limit", type=int, default=None, help="max books to scrape")
    parser.add_argument("--csv", default="books.csv")
    parser.add_argument("--xlsx", default="books.xlsx")
    args = parser.parse_args()

    start = time.time()
    books = scrape(limit=args.limit)
    log.info("Scraped %s books in %.1fs", len(books), time.time() - start)

    export_csv(books, args.csv)
    export_excel(books, args.xlsx)

    if books:
        avg = sum(b.price_gbp for b in books) / len(books)
        in_stock = sum(b.in_stock for b in books)
        log.info("Average price: £%.2f | In stock: %s/%s", avg, in_stock, len(books))


if __name__ == "__main__":
    main()
