"""Retrieval check: is the deciding clause in the top 5? Compares three set-ups on our own questions.
Run from the repository folder:  python eval/retrieval_eval.py"""
import importlib.util, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("lsapp", os.path.join(HERE, "..", "app", "app.py"))
A = importlib.util.module_from_spec(spec); sys.modules["lsapp"] = A; spec.loader.exec_module(A)
Q = [json.loads(l) for l in open(os.path.join(HERE, "retrieval_questions.jsonl"), encoding="utf-8")]


def hit(results, want):
    return any(want["file"] in r["file"] and r["loc"] == want["loc"] for r in results[:5])


def bm25_only(q, where=None):
    s = A.K.index.bm25.get_scores(A.stems(q))
    ok = [i for i, c in enumerate(A.K.chunks) if where is None or where(c)]
    return [A.K.chunks[i] for i in sorted(ok, key=lambda i: -s[i])[:5]]


setups = {
    "BM25 only, no metadata filter": lambda q: bm25_only(q),
    "BM25 + char n-gram (RRF), no filter": lambda q: A.K.index.search(q, k=5),
    "Hybrid + metadata filter + authority boost": lambda q: A.K.index.search(q, k=5, where=A.authoritative),
}
for name, fn in setups.items():
    res = [(x, fn(x["question"])) for x in Q]
    h5 = sum(hit(r, x["deciding"]) for x, r in res)
    h1 = sum(hit(r[:1], x["deciding"]) for x, r in res)
    print(f"{name:<46} recall@5 {h5}/{len(Q)} ({100 * h5 // len(Q)}%)   recall@1 {h1}/{len(Q)} ({100 * h1 // len(Q)}%)")
    kinds = {}
    for x, r in res:
        k = x.get("kind", "text PDF, Word or Markdown")
        a, b = kinds.get(k, (0, 0))
        kinds[k] = (a + hit(r, x["deciding"]), b + 1)
    print("    by kind: " + "; ".join(f"{k} {a}/{b}" for k, (a, b) in kinds.items()))
