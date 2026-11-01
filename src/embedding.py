import argparse
import os
os.environ["HF_HUB_OFFLINE"] = "1"
import json
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CHROMA_DIR = ROOT / "chroma_db"

MODEL_NAME = "BAAI/bge-m3"
COLLECTION_NAME = "labor_law"

# test questions: the last one is outside the law on purpose,
# so you can see what a "no match" score looks like
TEST_QUESTIONS = [
    "كم مدة الإجازة السنوية؟",
    "متى أستحق مكافأة نهاية الخدمة؟",
    "كم ساعات العمل في اليوم؟",
    "ما هو أفضل مطعم في المدينة؟",
]


def load_chunks(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def build_embedding_text(chunk):
    """Heading + text. The heading (bab, fasl, article number) carries topic words
    that help matching. The stored document stays the clean text."""
    heading = [chunk["bab"], chunk["fasl"], f"المادة {chunk['article_number']}"]
    return "\n".join(h for h in heading if h) + "\n" + chunk["text"]


def load_model():
    # first run downloads ~2 GB, later runs use the local cache
    return SentenceTransformer(MODEL_NAME)


def embed_texts(texts, model):
    # normalize_embeddings=True makes cosine similarity work properly
    return model.encode(texts, normalize_embeddings=True, show_progress_bar=True, batch_size=16).tolist()


def build_collection(chunks, model):
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    try:
        client.delete_collection(COLLECTION_NAME)  # rebuild from scratch, no duplicates
    except Exception:
        pass  # first run: nothing to delete
    collection = client.create_collection(COLLECTION_NAME, metadata={"hnsw:space": "cosine"})

    embeddings = embed_texts([build_embedding_text(c) for c in chunks], model)
    collection.add(
        ids=[c["id"] for c in chunks],
        documents=[c["text"] for c in chunks],
        embeddings=embeddings,
        metadatas=[
            {
                "article_number": c["article_number"],
                "bab_number": c["bab_number"],
                "bab": c["bab"],
                "fasl": c["fasl"],
                "part": c["part"],
                "total_parts": c["total_parts"],
                "url": c["url"],
            }
            for c in chunks
        ],
    )
    return collection


def load_collection():
    """Open the existing collection (used later by retrieval.py)."""
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    return client.get_collection(COLLECTION_NAME)


def search(query, model, collection, k=5):
    """Return the k closest chunks. score = cosine similarity (higher is closer)."""
    query_embedding = model.encode([query], normalize_embeddings=True).tolist()
    result = collection.query(query_embeddings=query_embedding, n_results=k)

    hits = []
    for chunk_id, text, meta, distance in zip(
        result["ids"][0], result["documents"][0], result["metadatas"][0], result["distances"][0]
    ):
        hits.append(
            {
                "id": chunk_id,
                "article_number": meta["article_number"],
                "text": text,
                "score": 1 - distance,  # Chroma returns distance, not similarity
            }
        )
    return hits


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--build", action="store_true", help="rebuild the ChromaDB index")
    args = parser.parse_args()

    model = load_model()
    if args.build:
        chunks = load_chunks(DATA_DIR / "chunks.json")
        collection = build_collection(chunks, model)
    else:
        try:
            collection = load_collection()
        except Exception:
            print("No index found. Run once with:  python src/embedding.py --build")
            return
    print("indexed chunks:", collection.count())

    for number, question in enumerate(TEST_QUESTIONS, start=1):
        print(f"\nquestion {number}:")
        for hit in search(question, model, collection, k=3):
            print(f"  {hit['id']}  score={hit['score']:.3f}")

if __name__ == "__main__":
    main()