import json
from pathlib import Path
 
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
 
MAX_CHARS = 1500  # longer articles are split into several chunks
 
 
def load_articles(path):
    """Read the articles produced by scraper.py."""
    return json.loads(Path(path).read_text(encoding="utf-8"))
 
 
def split_text(text, max_chars):
    """Split a long text into parts of at most ~max_chars, breaking only between lines."""
    if len(text) <= max_chars:
        return [text]
 
    parts = []
    current = ""
    for line in text.split("\n"):
        if current and len(current) + 1 + len(line) > max_chars:
            parts.append(current)  # current part is full, start a new one
            current = line
        else:
            current = f"{current}\n{line}" if current else line
    if current:
        parts.append(current)
    return parts
 
 
def make_chunks(articles, max_chars=MAX_CHARS):
    """Turn articles into chunks. Repealed articles are skipped.
 
    The id uses the article's position in the original file, so ids stay stable
    even if the repealed/active filtering changes later.
    """
    chunks = []
    for index, article in enumerate(articles, start=1):
        if article["repealed"]:
            continue
 
        parts = split_text(article["text"], max_chars)
        for part_number, text in enumerate(parts, start=1):
            chunks.append(
                {
                    "id": f"art-{index:03d}-{part_number}",
                    "article_number": article["article_number"],
                    "bab_number": article["bab_number"],
                    "bab": article["bab"],
                    "fasl": article["fasl"],
                    "part": part_number,
                    "total_parts": len(parts),
                    "text": text,
                    "url": article["url"],
                }
            )
    return chunks
 
 
def save_chunks(chunks, path):
    Path(path).write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
 
 
def main():
    articles = load_articles(DATA_DIR / "labor_law.json")
    chunks = make_chunks(articles)
 
    # sanity checks
    ids = [c["id"] for c in chunks]
    assert len(ids) == len(set(ids)), "duplicate chunk ids"
    assert all(c["text"].strip() for c in chunks), "empty chunk found"
 
    out_file = DATA_DIR / "chunks.json"
    save_chunks(chunks, out_file)
 
    active = sum(1 for a in articles if not a["repealed"])
    print("articles:", len(articles), "| active:", active)
    print("chunks:", len(chunks))
    print("split articles:", len({c["article_number"] for c in chunks if c["total_parts"] > 1}))
    print("longest chunk (chars):", max(len(c["text"]) for c in chunks))
    print("Saved to:", out_file)
 
 
if __name__ == "__main__":
    main()