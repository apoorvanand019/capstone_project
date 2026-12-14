"""Client that fetches countries from the API, prints them, and exports a CSV."""

from pathlib import Path

import pandas as pd
import requests

API_URL = "http://127.0.0.1:8000/countries"
CSV_PATH = Path(__file__).resolve().parent / "exported_countries.csv"


def fetch_countries() -> list[dict]:
    response = requests.get(API_URL, timeout=10)
    response.raise_for_status()
    return response.json()


def main() -> None:
    payload = fetch_countries()
    print("GET /countries payload:")
    print(payload)

    df = pd.DataFrame(payload)
    print("\n" + df.to_string(index=False))

    df.to_csv(CSV_PATH, index=False)
    print(f"\nExported {len(df)} rows to {CSV_PATH}")


if __name__ == "__main__":
    main()
