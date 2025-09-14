"""Utilities to parse card links from foursouls.ru.

This module crawls paginated search results and extracts card URLs
and derived names, saving them into a CSV file.
"""

import re
from typing import Dict, List

import pandas as pd
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://foursouls.ru/card-search?origin=b2"


def extract_name_from_url(url: str) -> str:
    """Extract the substring after 'cards/b2-' up to the next '/'.

    Args:
        url: Full card URL.

    Returns:
        Extracted name or an empty string if pattern not found.
    """
    match = re.search(r"cards/b2-([^/]+)", url)
    return match.group(1) if match else ""


def get_card_links_from_page(page_url: str) -> List[Dict[str, str]]:
    """Fetch a page and collect card links and names.

    Args:
        page_url: URL of the search result page.

    Returns:
        List of dicts with keys 'url' and 'name'.
    """
    response = requests.get(page_url, timeout=30)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    cards: List[Dict[str, str]] = []
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if "/cards/" in href and "cards/b2-" in href:
            full_url = href if href.startswith("http") else "https://foursouls.ru" + href
            name = extract_name_from_url(full_url)
            cards.append({"url": full_url, "name": name})
    return cards


def main() -> None:
    """Crawl all pages and save results to a CSV file."""
    page = 1
    seen = set()
    all_cards: List[Dict[str, str]] = []

    while True:
        url = f"{BASE_URL}&page={page}"
        print(f"Parse page {page}: {url}")
        cards = get_card_links_from_page(url)
        new_cards = [card for card in cards if card["url"] not in seen]
        if not new_cards:
            break
        for card in new_cards:
            seen.add(card["url"])
            all_cards.append(card)
        page += 1

    df = pd.DataFrame(all_cards)
    df.to_csv("foursouls_card_links.csv", index=False)
    print(f"Saved {len(all_cards)} records to foursouls_card_links.csv")


if __name__ == "__main__":
    main()
