import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Referer": "https://www.google.com/",
}

URL = "https://www.espncricinfo.com/live-cricket-score"


def fetch_ipl_score() -> list[dict]:
    """
    Scrapes ESPNCricinfo live scores page for IPL matches.
    """
    session = requests.Session()
    response = session.get(URL, headers=HEADERS, timeout=15)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    return _parse_matches(soup)


def _parse_matches(soup: BeautifulSoup) -> list[dict]:
    matches = []

    for card in soup.select("div[class*='match-score-block'], article"):
        series_tag = card.select_one(
            "p[class*='series'], span[class*='series'], "
            "[class*='league-name'], [class*='tournament']"
        )
        series = series_tag.get_text(strip=True) if series_tag else ""

        if "ipl" not in series.lower() and "indian premier league" not in series.lower():
            continue

        title_tag = card.select_one(
            "[class*='match-title'], [class*='team-name'], h3, h2"
        )
        title = title_tag.get_text(strip=True) if title_tag else ""

        status_tag = card.select_one(
            "[class*='status'], [class*='result'], [class*='live-score']"
        )
        status = status_tag.get_text(strip=True) if status_tag else ""

        score_tags = card.select("[class*='score']")
        score = " | ".join(t.get_text(strip=True) for t in score_tags if t.get_text(strip=True))

        link_tag = card.select_one("a[href]")
        url = ("https://www.espncricinfo.com" + link_tag["href"]) if link_tag else ""

        matches.append(
            {
                "title": title,
                "series": series,
                "status": status,
                "score": score,
                "url": url,
            }
        )

    return matches


if __name__ == "__main__":
    import json

    matches = fetch_ipl_score()
    if matches:
        print(json.dumps(matches, indent=2))
    else:
        print("No IPL matches found (may be off-season or page structure changed).")
