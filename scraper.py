import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import json, time, os

class CTSVScraper:
    def __init__(self, base_url):
        self.base_url = base_url
        self.visited = set()
        self.documents = []
        self.headers = {"User-Agent": "Mozilla/5.0"}

    def scrape_page(self, url):
        if url in self.visited:
            return None
        self.visited.add(url)
        try:
            resp = requests.get(url, headers=self.headers, timeout=10)
            resp.encoding = "utf-8"
            soup = BeautifulSoup(resp.text, "html.parser")
            title = soup.find("h1") or soup.find("title")
            title_text = title.get_text(strip=True) if title else url
            content_div = (
                soup.find("div", class_="content") or
                soup.find("div", class_="entry-content") or
                soup.find("article") or soup.find("main")
            )
            if not content_div:
                return None
            for tag in content_div(["script","style","nav","footer"]):
                tag.decompose()
            text = content_div.get_text(separator="\n", strip=True)
            if len(text) < 100:
                return None
            return {"url": url, "title": title_text, "content": text}
        except Exception as e:
            print(f"Loi: {url} - {e}")
            return None

    def crawl(self, start_url, max_pages=100):
        queue = [start_url]
        while queue and len(self.visited) < max_pages:
            url = queue.pop(0)
            print(f"Scraping: {url}")
            doc = self.scrape_page(url)
            if doc:
                self.documents.append(doc)
            try:
                resp = requests.get(url, headers=self.headers, timeout=10)
                soup = BeautifulSoup(resp.text, "html.parser")
                for a in soup.find_all("a", href=True):
                    full_url = urljoin(url, a["href"])
                    if (urlparse(full_url).netloc == urlparse(self.base_url).netloc
                            and full_url not in self.visited
                            and "#" not in full_url):
                        queue.append(full_url)
            except:
                pass
            time.sleep(0.5)
        return self.documents

    def save(self, path="data/raw_docs.json"):
        os.makedirs("data", exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.documents, f, ensure_ascii=False, indent=2)
        print(f"Da luu {len(self.documents)} trang vao {path}")

if __name__ == "__main__":
    BASE_URL = "https://ctsv.truongban.edu.vn"  # ← Đổi URL tại đây
    scraper = CTSVScraper(BASE_URL)
    scraper.crawl(BASE_URL, max_pages=200)
    scraper.save()
