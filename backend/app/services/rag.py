
import json, re
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from ..config import KB_DIR

class KnowledgeRetriever:
    def __init__(self):
        data=json.loads((KB_DIR/"kb.json").read_text(encoding="utf-8"))
        self.docs=data
        self.vectorizer=TfidfVectorizer(ngram_range=(1,2), sublinear_tf=True)
        self.matrix=self.vectorizer.fit_transform([d["title"]+" "+d["content"] for d in data])

    def search(self, query, top_k=3):
        q=self.vectorizer.transform([query])
        scores=(self.matrix @ q.T).toarray().ravel()
        idx=np.argsort(scores)[::-1][:top_k]
        return [{**self.docs[i], "score":float(scores[i])} for i in idx if scores[i] > 0]

retriever=KnowledgeRetriever()
