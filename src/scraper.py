import requests
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent   # جذر المشروع
DATA_DIR = ROOT / "data"
HEADERS = {"User-Agent": "Mozilla/5.0 (student project - labor law RAG)"}

def get_html(url):
    response = requests.get(url, headers=HEADERS, timeout=15)
    response.raise_for_status()
    response.encoding = "utf-8"
    return response.text

def get_chapter_links(index_url):
    ...  

def parse_chapter(html, bab_name, url):
    ...  

def main():
    ...   

if __name__ == "__main__":
    url = "https://www.hrsd.gov.sa/knowledge-centre/%D9%86%D8%B8%D8%A7%D9%85-%D8%A7%D9%84%D8%B9%D9%85%D9%84"
    html = get_html(url)

    cache_dir = DATA_DIR / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)

    out_file = cache_dir / "index.html"
    out_file.write_text(html, encoding="utf-8")
    print("Saved to:", out_file)