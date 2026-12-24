import hashlib
from collections import Counter

def normalize(text: str) -> str:
    return " ".join(text.split()).lower()

def cid(text: str) -> str:
    """Content ID using SHA-256 of normalized text"""
    return hashlib.sha256(normalize(text).encode()).hexdigest()

def shingles(text: str, k: int = 5):
    toks = normalize(text).split()
    return [" ".join(toks[i:i+k]) for i in range(max(0, len(toks)-k+1))]

LSH = {}  # bucket_hash -> [CID]

def index_lsh(cid_val: str, text: str):
    for s in shingles(text):
        h = hashlib.md5(s.encode()).hexdigest()[:8]
        LSH.setdefault(h, []).append(cid_val)

def query_lsh(text: str, top: int = 50):
    hits = []
    for s in shingles(text):
        h = hashlib.md5(s.encode()).hexdigest()[:8]
        hits.extend(LSH.get(h, []))
    return [cid for cid, _ in Counter(hits).most_common(top)]