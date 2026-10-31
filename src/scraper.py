import json
import re
import time
from datetime import date
from pathlib import Path
from urllib.parse import urljoin
 
import requests
from bs4 import BeautifulSoup, Tag
 
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CACHE_DIR = DATA_DIR / "cache"
 
BASE_URL = "https://www.hrsd.gov.sa"
INDEX_URL = BASE_URL + "/knowledge-centre/%D9%86%D8%B8%D8%A7%D9%85-%D8%A7%D9%84%D8%B9%D9%85%D9%84"
EXCLUDED = {"/node/1083147"}  # صفحة المستفيد (مو باب)
HEADERS = {"User-Agent": "Mozilla/5.0 (student project - labor law RAG)"}
DELAY = 2  # ثواني بين كل طلب للموقع
 
 
def get_html(url):
    response = requests.get(url, headers=HEADERS, timeout=15)
    response.raise_for_status()
    response.encoding = "utf-8"
    return response.text
 
 
def fetch_cached(url, cache_file):
    """يقرأ الصفحة من الملف المحفوظ إن وجد، وإلا يجلبها من الموقع ويحفظها."""
    if cache_file.exists():
        return cache_file.read_text(encoding="utf-8")
    html = get_html(url)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(html, encoding="utf-8")
    time.sleep(DELAY)
    return html
 
 
def clean(text):
    return " ".join(text.split())
 
 
def get_chapter_links(html, base_url=BASE_URL):
    """ترجع قائمة (رقم الباب، اسمه، رابطه) للأبواب الـ 16."""
    soup = BeautifulSoup(html, "lxml")
    links, seen = [], set()
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if not re.fullmatch(r"/node/\d+", href) or href in EXCLUDED or href in seen:
            continue
        seen.add(href)
        links.append((len(links) + 1, clean(a.get_text(" ", strip=True)), urljoin(base_url, href)))
    assert len(links) == 16, f"عدد الأبواب {len(links)} بدل 16"
    return links
 
 
def parse_chapter(html, bab_number, bab_name, url):
    """ترجع قائمة مواد الباب، كل مادة قاموس فيه رقمها وفصلها ونصها."""
    soup = BeautifulSoup(html, "lxml")
    fasl = ""
    articles = []
    for h in soup.find_all("h4"):
        title = clean(h.get_text(" ", strip=True))
        if title.startswith("الفصل"):
            fasl = title
            continue
        if not title.startswith("المادة"):
            continue
 
        lines = []
        for sib in h.next_siblings:
            if not isinstance(sib, Tag):
                continue
            if sib.name == "h4":  # بداية مادة أو فصل جديد
                break
            if sib.name in ("ul", "ol"):
                lines += [clean(li.get_text(" ", strip=True)) for li in sib.find_all("li")]
            else:
                lines.append(clean(sib.get_text(" ", strip=True)))
        text = "\n".join(line for line in lines if line)
 
        number = clean(re.sub(r"^المادة", "", title)).strip(" :：()")
        articles.append(
            {
                "bab_number": bab_number,
                "bab": bab_name,
                "fasl": fasl,
                "article_number": number,
                "text": text,
                "repealed": "ملغ" in text.replace("ـ", "") and len(text) < 30,
                "url": url,
                "scraped_at": date.today().isoformat(),
            }
        )
    return articles
 
 
def main():
    index_html = fetch_cached(INDEX_URL, CACHE_DIR / "index.html")
    links = get_chapter_links(index_html)
    print("عدد الأبواب:", len(links))
 
    all_articles = []
    for bab_number, bab_name, url in links:
        html = fetch_cached(url, CACHE_DIR / f"bab_{bab_number:02d}.html")
        articles = parse_chapter(html, bab_number, bab_name, url)
        print(f"باب {bab_number}: {len(articles)} مادة")
        if not articles:
            print("  تحذير: ما استخرجت أي مادة من هذا الباب، افحص ملف الـ cache.")
        all_articles.extend(articles)
 
    DATA_DIR.mkdir(exist_ok=True)
    out_file = DATA_DIR / "labor_law.json"
    out_file.write_text(json.dumps(all_articles, ensure_ascii=False, indent=2), encoding="utf-8")
    print("إجمالي المواد:", len(all_articles))
    print("Saved to:", out_file)
 
 
if __name__ == "__main__":
    main()