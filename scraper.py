"""Scrape the first 20 countries from scrapethissite.com and store them in SQLite."""

import requests
from bs4 import BeautifulSoup

from database import CountryDatabaseManager

URL = "https://www.scrapethissite.com/pages/simple/"
COUNTRY_LIMIT = 20


def scrape_countries(limit: int = COUNTRY_LIMIT) -> list[dict]:
    response = requests.get(URL, timeout=15)
    response.raise_for_status()
    # Pass raw bytes so BeautifulSoup honours the page's <meta charset>; response.text
    # would fall back to ISO-8859-1 and mangle names like "Åland Islands".
    soup = BeautifulSoup(response.content, "html.parser")

    countries = []
    for block in soup.select("div.country")[:limit]:
        name = block.select_one("h3.country-name").get_text(strip=True)
        capital = block.select_one("span.country-capital").get_text(strip=True)
        population = int(block.select_one("span.country-population").get_text(strip=True))
        area = float(block.select_one("span.country-area").get_text(strip=True))
        countries.append(
            {"name": name, "capital": capital, "population": population, "area": area}
        )
    return countries


if __name__ == "__main__":
    data = scrape_countries()
    db = CountryDatabaseManager()
    db.clear()
    for country in data:
        db.create(country)
    print(f"Stored {len(data)} countries in {db.db_path}")
