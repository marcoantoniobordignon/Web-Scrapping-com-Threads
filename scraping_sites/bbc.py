from bs4 import BeautifulSoup
import requests
import pickle
from pathlib import Path
import hashlib


class Bbc:

    def __init__(self):
        self.siteName = "Bbc"
        self._path_file = Path(__file__).parent / f"{self.siteName}_news.pkl"
        self.news = self._read_file()

    # ================== CORE ==================

    def _update_news(self):
        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; NewsBot/1.0)"
        }

        response = requests.get(
            "https://www.bbc.com/portuguese/topics/cr50y580rjxt",
            headers=headers,
            timeout=10
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        scraped = []

        for h2 in soup.find_all("h2"):
            if not h2.a:
                continue

            titulo = h2.a.text.strip()
            link = h2.a.get("href")

            if not link:
                continue

            news_id = hashlib.sha256(link.encode()).hexdigest()

            scraped.append({
                "id": news_id,
                "titulo": titulo,
                "link": link
            })

        # merge com arquivo
        stored = {n["id"]: n for n in self.news}

        for item in scraped:
            stored.setdefault(item["id"], item)

        self.news = list(stored.values())
        self._write_file(self.news)

    # ================== FILE ==================

    def _write_file(self, data):
        with open(self._path_file, "wb") as fb:
            pickle.dump(data, fb)

    def _read_file(self):
        if not self._path_file.exists():
            return []
        with open(self._path_file, "rb") as fb:
            return pickle.load(fb)
