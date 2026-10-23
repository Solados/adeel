from pathlib import Path
from bs4 import BeautifulSoup

html = Path("data/cache/index.html").read_text(encoding="utf-8")
soup = BeautifulSoup(html, "lxml")

for a in soup.find_all("a", href=True):
    if "/node/" in a["href"]:
        print(a.get_text(strip=True), "|", a["href"])