"""Semantic memory: search over the notes. Default TF-IDF (works offline, no setup).
Set RAG_BACKEND=chroma in .env to use Chroma + Ollama nomic-embed-text embeddings instead."""
import hashlib
import re

from core import audit
from core.config import CHROMA_DIR, EMBED_MODEL, NOTES_DIR, RAG_BACKEND
from tools.pdf_tool import SUPPORTED, load_notes

MIN_SCORE = {"tfidf": 0.06, "chroma": 0.35}   # below this a chunk is "not relevant"
_cache = {}
STOP = set("""a an the is are was were be been of to in on for and or with what why how when which who whom
explain describe define tell me about give please can could would should do does did you your my i it its this that
these those vs versus between difference example examples simple words short detail details today now""".split())


def _words(text: str) -> set:
    return {w[:-1] if w.endswith("s") and len(w) > 4 else w
            for w in re.findall(r"[a-z][a-z\-]{2,}", text.lower()) if w not in STOP}


def _signature(folder):
    return tuple(sorted((p.name, p.stat().st_mtime) for p in folder.glob("*") if p.suffix.lower() in SUPPORTED))


class NotesIndex:
    def __init__(self, folder=NOTES_DIR, backend=RAG_BACKEND):
        self.chunks = load_notes(folder)
        self.backend = backend if self.chunks else "tfidf"
        self.vocab = {w for c in self.chunks for w in _words(c["topic"] + " " + c["text"])}
        if self.backend == "chroma":
            try:
                self._build_chroma(folder)
            except Exception as e:   # embeddings model missing / Ollama off -> keep working with TF-IDF
                audit.log("rag_fallback", "memory", error=str(e)[:200])
                self.backend = "tfidf"
        if self.backend == "tfidf" and self.chunks:
            from sklearn.feature_extraction.text import TfidfVectorizer
            self.vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
            self.matrix = self.vec.fit_transform([f"{c['topic']} {c['topic']} {c['text']}" for c in self.chunks])

    def _build_chroma(self, folder):
        import chromadb
        from langchain_ollama import OllamaEmbeddings
        self.emb = OllamaEmbeddings(model=EMBED_MODEL)
        client = chromadb.PersistentClient(path=str(CHROMA_DIR))
        name = "notes_" + hashlib.md5(repr(_signature(folder)).encode()).hexdigest()[:12]
        self.col = client.get_or_create_collection(name, metadata={"hnsw:space": "cosine"})
        if self.col.count() != len(self.chunks):
            texts = [f"{c['topic']}: {c['text']}" for c in self.chunks]
            self.col.upsert(ids=[c["id"] for c in self.chunks], documents=texts,
                            embeddings=self.emb.embed_documents(texts))

    def coverage(self, query: str) -> float:
        """Share of the question's key words that appear anywhere in the notes (off-topic check)."""
        words = _words(query)
        return sum(w in self.vocab for w in words) / len(words) if words else 0.0

    def search(self, query: str, k: int = 4) -> list:
        if not self.chunks or not query.strip() or self.coverage(query) < 0.6:
            return []
        if self.backend == "chroma":
            res = self.col.query(query_embeddings=[self.emb.embed_query(query)], n_results=min(k, len(self.chunks)))
            by_id = {c["id"]: c for c in self.chunks}
            hits = [dict(by_id[i], score=round(1 - d, 3)) for i, d in zip(res["ids"][0], res["distances"][0])]
        else:
            from sklearn.metrics.pairwise import cosine_similarity
            sims = cosine_similarity(self.vec.transform([query]), self.matrix)[0]
            top = sims.argsort()[::-1][:k]
            hits = [dict(self.chunks[i], score=round(float(sims[i]), 3)) for i in top]
        return [h for h in hits if h["score"] >= MIN_SCORE[self.backend]]

    def topics(self) -> list:
        seen = []
        for c in self.chunks:
            if c["topic"] not in seen:
                seen.append(c["topic"])
        return seen

    def topic_text(self, topic: str, limit: int = 3500) -> str:
        return " ".join(c["text"] for c in self.chunks if c["topic"] == topic)[:limit]

    def stats(self) -> dict:
        files = sorted({c["source"] for c in self.chunks})
        return {"files": files, "chunks": len(self.chunks), "topics": len(self.topics()), "backend": self.backend}


def get_index(folder=NOTES_DIR) -> NotesIndex:
    """Index is rebuilt only when a notes file is added/changed."""
    key = (str(folder), _signature(folder), RAG_BACKEND)
    if key not in _cache:
        _cache.clear()
        _cache[key] = NotesIndex(folder)
    return _cache[key]
