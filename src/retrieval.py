import re

from rank_bm25 import BM25Okapi

try:  # works when imported from the project root (app.py): from src.retrieval import ...
    from src.embedding import DATA_DIR, TEST_QUESTIONS, build_embedding_text, load_chunks
    from src.embedding import load_collection, load_model
    from src.embedding import search as dense_search
except ImportError:  # works when run directly: python src/retrieval.py
    from embedding import DATA_DIR, TEST_QUESTIONS, build_embedding_text, load_chunks
    from embedding import load_collection, load_model
    from embedding import search as dense_search

CANDIDATES = 20  # how many results each search (BM25 / dense) contributes before fusion
RRF_K = 60       # standard constant for Reciprocal Rank Fusion

# Relevance thresholds. These are STARTING GUESSES: tune them with eval/questions.json.
# A result counts as relevant if EITHER score passes its threshold.
DENSE_MIN = 0.45  # cosine similarity (0 to 1)
BM25_MIN = 8.0    # raw BM25 score (depends on corpus size and query length)

# ---------- Arabic text processing (for BM25) ----------

_DIACRITICS = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
_AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
_PREFIXES = ("وال", "بال", "كال", "فال", "لل", "ال")  # longest first

# very common words that don't help search (already in normalized form)
_STOPWORDS = {
    "في", "من", "علي", "الي", "عن", "هل", "كم", "ما", "ماذا", "متي", "كيف", "هو", "هي",
    "التي", "الذي", "ان", "او", "ثم", "هذا", "هذه", "ذلك", "كان", "يكون", "لا", "مع",
    "بعد", "قبل", "عند", "اذا", "كل", "اي", "انا", "لي", "له", "لها",
}


def normalize_arabic(text):
    text = text.translate(_AR_DIGITS)
    text = _DIACRITICS.sub("", text)
    text = re.sub("[إأآٱ]", "ا", text)
    return text.replace("ى", "ي").replace("ة", "ه")


def tokenize(text):
    """Normalize, split into words, drop stopwords, strip the 'ال' prefix."""
    tokens = []
    for word in re.findall(r"\w+", normalize_arabic(text.lower())):
        if word in _STOPWORDS:
            continue
        for prefix in _PREFIXES:
            if word.startswith(prefix) and len(word) > len(prefix) + 2:
                word = word[len(prefix):]
                break
        tokens.append(word)
    return tokens


# ---------- Reciprocal Rank Fusion ----------

def rrf(rankings, k=RRF_K):
    """Merge several ranked lists of ids into one score per id.
    Each list gives an id 1 / (k + rank); the scores are summed."""
    scores = {}
    for ranking in rankings:
        for rank, doc_id in enumerate(ranking, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    return scores


# ---------- Hybrid retriever ----------

class HybridRetriever:
    """BM25 + dense (ChromaDB) search, fused with RRF.
    Create it ONCE (it loads the model and builds the BM25 index), then call .search()."""

    def __init__(self):
        self.chunks = load_chunks(DATA_DIR / "chunks.json")
        self.ids = [c["id"] for c in self.chunks]
        self.by_id = {c["id"]: c for c in self.chunks}

        # BM25 over the same text used for the embeddings
        self.bm25 = BM25Okapi([tokenize(build_embedding_text(c)) for c in self.chunks])

        self.model = load_model()
        self.collection = load_collection()

    def search(self, query, k=5, only_relevant=True):
        """Return up to k chunks, best first. With only_relevant=True, chunks below
        both thresholds are dropped, so an empty list means "no related article"."""
        # 1) dense search
        dense_hits = dense_search(query, self.model, self.collection, k=CANDIDATES)
        dense_score = {h["id"]: h["score"] for h in dense_hits}
        dense_ranking = [h["id"] for h in dense_hits]

        # 2) BM25 search
        scores = self.bm25.get_scores(tokenize(query))
        bm25_score = {chunk_id: float(s) for chunk_id, s in zip(self.ids, scores)}
        top = sorted(bm25_score, key=bm25_score.get, reverse=True)[:CANDIDATES]
        bm25_ranking = [chunk_id for chunk_id in top if bm25_score[chunk_id] > 0]

        # 3) fuse the two rankings
        fused = rrf([dense_ranking, bm25_ranking])
        ranked = sorted(fused, key=fused.get, reverse=True)

        # 4) build results, applying the relevance thresholds
        results = []
        for chunk_id in ranked:
            dense = dense_score.get(chunk_id, 0.0)
            bm25 = bm25_score[chunk_id]
            relevant = dense >= DENSE_MIN or bm25 >= BM25_MIN
            if only_relevant and not relevant:
                continue
            results.append(
                {
                    **self.by_id[chunk_id],
                    "dense_score": dense,
                    "bm25_score": bm25,
                    "rrf_score": fused[chunk_id],
                    "relevant": relevant,
                }
            )
            if len(results) == k:
                break
        return results


def main():
    retriever = HybridRetriever()
    for number, question in enumerate(TEST_QUESTIONS, start=1):
        print(f"\nquestion {number}:")
        hits = retriever.search(question, k=3, only_relevant=False)
        for hit in hits:
            print(
                f"  {hit['id']}  dense={hit['dense_score']:.3f}  "
                f"bm25={hit['bm25_score']:.1f}  relevant={hit['relevant']}"
            )
        if not any(h["relevant"] for h in hits):
            print("  -> no related article (the app would say so)")


if __name__ == "__main__":
    main()