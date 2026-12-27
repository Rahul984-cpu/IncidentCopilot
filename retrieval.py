import math
import re
from collections import Counter

import numpy as np


def words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def rank(query, passages, encoder=None):
    tokens = [Counter(words(text)) for text in passages]
    lengths = [sum(row.values()) for row in tokens]
    avg = max(1, sum(lengths) / len(tokens))
    scores = [0.0] * len(tokens)
    for term in set(words(query)):
        count = sum(term in row for row in tokens)
        weight = math.log1p((len(tokens) - count + 0.5) / (count + 0.5))
        for i, row in enumerate(tokens):
            freq = row[term]
            scores[i] += weight * freq * 2.2 / (freq + 1.2 * (0.25 + 0.75 * lengths[i] / avg))
    lexical = np.argsort(-np.array(scores))
    if encoder is None:
        return lexical[:3]
    import faiss
    vectors = encoder.encode(passages, normalize_embeddings=True).astype("float32")
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    vector = encoder.encode([query], normalize_embeddings=True).astype("float32")
    _, dense = index.search(vector, len(passages))
    fused = np.zeros(len(passages))
    for order in (lexical, dense[0]):
        for position, i in enumerate(order, 1):
            fused[i] += 1 / (60 + position)
    return np.argsort(-fused)[:3]
