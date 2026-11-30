"""Answer generation.

LLM_PROVIDER (set in .env):
  ollama  -> local model through Ollama (free, offline)
"""
import os
import re
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent

try:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
except ImportError:  # python-dotenv is optional: without it, set the variables in the terminal
    pass

MAX_CONTEXT_ARTICLES = 4  # how many retrieved articles are sent to the model

NO_MATCH_MESSAGE = "لم نجد مادة مرتبطة بسؤالك في نظام العمل. جرّب صياغة أخرى أو راجع النص الرسمي للنظام."

SYSTEM_PROMPT = """أنت مساعد يشرح نظام العمل السعودي بلغة عربية مبسطة وواضحة.
القواعد:
1. أجب فقط اعتمادًا على المواد المرفقة أدناه، ولا تضف معلومات من خارجها.
2. اذكر رقم المادة التي تستند إليها بجانب كل معلومة، بصيغة (المادة X).
3. إذا لم تكفِ المواد للإجابة، قل ذلك صراحة ولا تخمّن.
4. لا تخترع أرقامًا أو مددًا أو نسبًا غير موجودة في النص.
5. اختم بسطر قصير: هذه معلومات عامة للتوعية وليست استشارة قانونية."""

REWRITE_PROMPT = """أعد صياغة سؤال المستخدم التالي بصيغة قانونية فصحى موجزة تناسب البحث في نظام العمل السعودي.
اكتب الصياغة الجديدة فقط في سطر واحد، بدون شرح."""

_THINK_BLOCK = re.compile(r"<think>.*?</think>", re.DOTALL)


def get_provider():
    return os.getenv("LLM_PROVIDER", "none").strip().lower()


# ---------- calling the models ----------

def call_ollama(system, user):
    base = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
    model = os.getenv("OLLAMA_MODEL", "qwen3.5:9b")
    num_ctx = int(os.getenv("OLLAMA_NUM_CTX", "8192"))
    payload = {
        "model": model,
        "stream": False,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        # num_ctx: room for the prompt + articles. Lower it (e.g. 6144) if `ollama ps`
        # shows the model spilling over to the CPU.
        "options": {"temperature": 0.2, "num_ctx": num_ctx},
    }

    # Qwen3.5 can "think" before answering, which only makes this task slower.
    # OLLAMA_THINK=false (default) turns it off; "true" turns it on;
    # set it to an empty value to send nothing (for models without a thinking mode).
    think = os.getenv("OLLAMA_THINK", "false").strip().lower()
    if think in ("true", "false"):
        payload["think"] = think == "true"

    try:
        response = requests.post(f"{base}/api/chat", json=payload, timeout=300)
    except requests.exceptions.ConnectionError:
        raise RuntimeError(f"Can't reach Ollama at {base}. Start the Ollama app (or run: ollama serve).")
    except requests.exceptions.Timeout:
        raise RuntimeError("Ollama took too long to answer (the first request loads the model; try again).")

    if response.status_code == 404:
        raise RuntimeError(f"Model '{model}' is not installed. Run: ollama pull {model}")
    if response.status_code >= 400:
        try:
            detail = response.json().get("error", "")
        except ValueError:
            detail = ""
        raise RuntimeError(f"Ollama error {response.status_code}: {detail}")

    content = response.json()["message"]["content"]
    if not content.strip():
        raise RuntimeError("Ollama returned an empty answer. Try OLLAMA_THINK=false in .env.")
    return content


def call_gemini(system, user):
    key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "").strip()
    if not key or not model:
        raise RuntimeError(
            "Set GEMINI_API_KEY and GEMINI_MODEL in .env (copy the model id from Google AI Studio)."
        )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "system_instruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": user}]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 1024},
    }
    # the key goes in a header (not in the URL) so it never shows up in error messages
    headers = {"x-goog-api-key": key, "Content-Type": "application/json"}
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=60)
    except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
        raise RuntimeError("Can't reach the Gemini API. Check your internet connection.")
    if response.status_code == 429:
        raise RuntimeError("Gemini rate limit reached. Wait a minute and try again.")
    response.raise_for_status()
    data = response.json()
    try:
        parts = data["candidates"][0]["content"]["parts"]
    except (KeyError, IndexError):
        raise RuntimeError(f"Gemini returned no answer: {str(data)[:300]}")
    return "".join(part.get("text", "") for part in parts)


def call_llm(system, user):
    provider = get_provider()
    if provider == "ollama":
        text = call_ollama(system, user)
    elif provider == "gemini":
        text = call_gemini(system, user)
    else:
        raise ValueError(f"Unsupported LLM_PROVIDER: {provider!r} (use none, ollama or gemini)")
    # some models (e.g. qwen3) print their reasoning inside <think> tags: remove it
    return _THINK_BLOCK.sub("", text).strip()


# ---------- pipeline pieces ----------

def build_context(hits):
    return "\n\n".join(f"[المادة {h['article_number']}]\n{h['text']}" for h in hits)


def rewrite_query(question):
    """Optional: turn a casual question into a formal legal phrasing before searching."""
    enabled = os.getenv("REWRITE_QUERY", "false").strip().lower() in ("1", "true", "yes", "on")
    if get_provider() == "none" or not enabled:
        return question
    try:
        lines = call_llm(REWRITE_PROMPT, question).splitlines()
        return lines[0].strip() if lines and lines[0].strip() else question
    except Exception:
        return question  # a failed rewrite must not break the search


def generate_answer(question, hits):
    provider = get_provider()
    hits = hits[:MAX_CONTEXT_ARTICLES]

    if provider == "none":
        answer = "\n\n".join(f"المادة {h['article_number']}:\n{h['text']}" for h in hits[:3])
        return {"answer": answer, "mode": "none"}

    user = f"المواد:\n{build_context(hits)}\n\nالسؤال: {question}"
    answer = call_llm(SYSTEM_PROMPT, user)
    return {
        "answer": answer,
        "mode": provider,
        # rough check: which retrieved article numbers does the answer mention?
        "mentioned_articles": [h["article_number"] for h in hits if h["article_number"] in answer],
    }


def ask(retriever, question, k=5):
    """Full pipeline: (rewrite) -> search -> relevance check -> answer."""
    query = rewrite_query(question)
    hits = retriever.search(query, k=k)
    if not hits:
        return {"matched": False, "answer": NO_MATCH_MESSAGE, "articles": [], "mode": get_provider()}

    result = generate_answer(question, hits)
    articles = [
        {
            "article_number": h["article_number"],
            "bab": h["bab"],
            "fasl": h["fasl"],
            "text": h["text"],
            "url": h["url"],
            "dense_score": h["dense_score"],
            "bm25_score": h["bm25_score"],
        }
        for h in hits
    ]
    return {"matched": True, "articles": articles, **result}


def main():
    try:
        from src.retrieval import TEST_QUESTIONS, HybridRetriever
    except ImportError:
        from retrieval import TEST_QUESTIONS, HybridRetriever

    retriever = HybridRetriever()
    print("provider:", get_provider())

    lines = []
    for number, question in enumerate(TEST_QUESTIONS, start=1):
        result = ask(retriever, question)
        print(f"question {number}: matched={result['matched']}  answer length={len(result['answer'])}")
        lines += [f"=== question {number}: {question}", f"matched: {result['matched']}", result["answer"], ""]

    # Arabic often looks scrambled in the terminal; read the answers in this file instead
    out_file = ROOT / "data" / "generate_test_output.txt"
    out_file.write_text("\n".join(lines), encoding="utf-8")
    print("Answers saved to:", out_file)


if __name__ == "__main__":
    main()