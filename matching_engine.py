"""
Semantic Matching Engine
TF-IDF + Optional SBERT + Fuzzy Matching

Author: CodeAlpha Internship Project
"""

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from fuzzywuzzy import fuzz
import warnings
warnings.filterwarnings("ignore")


class MatchingEngine:

    def __init__(self, use_sbert=True, sbert_model="all-MiniLM-L6-v2"):
        self.use_sbert = use_sbert
        self.sbert_model_name = sbert_model
        self.sbert_model = None

        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=1000,
            ngram_range=(1, 2)
        )

        self.faq_questions = []
        self.tfidf_matrix = None
        self.sbert_embeddings = None

        self.weights = {
            "tfidf": 0.4,
            "sbert": 0.4,
            "fuzzy": 0.2
        }

    # -------------------------
    # Fit engine
    # -------------------------
    def fit(self, faq_questions):
        if not faq_questions:
            self.faq_questions = []
            return

        self.faq_questions = faq_questions

        # TF-IDF
        self.tfidf_matrix = self.tfidf_vectorizer.fit_transform(faq_questions)

        # Lazy-load SBERT
        if self.use_sbert:
            try:
                from sentence_transformers import SentenceTransformer
                if self.sbert_model is None:
                    self.sbert_model = SentenceTransformer(self.sbert_model_name)

                self.sbert_embeddings = self.sbert_model.encode(
                    faq_questions,
                    convert_to_numpy=True,
                    show_progress_bar=False
                )
            except Exception:
                # Disable SBERT if it fails
                self.use_sbert = False
                self.weights = {"tfidf": 0.7, "sbert": 0.0, "fuzzy": 0.3}

    # -------------------------
    # Similarities
    # -------------------------
    def _tfidf_similarity(self, query):
        if self.tfidf_matrix is None:
            return np.zeros(len(self.faq_questions))

        query_vec = self.tfidf_vectorizer.transform([query])
        return cosine_similarity(query_vec, self.tfidf_matrix)[0]

    def _sbert_similarity(self, query):
        if not self.use_sbert or self.sbert_embeddings is None:
            return np.zeros(len(self.faq_questions))

        query_emb = self.sbert_model.encode(
            [query], convert_to_numpy=True, show_progress_bar=False
        )
        return cosine_similarity(query_emb, self.sbert_embeddings)[0]

    def _fuzzy_similarity(self, query):
        return np.array([
            fuzz.token_sort_ratio(query.lower(), q.lower()) / 100
            for q in self.faq_questions
        ])

    # -------------------------
    # Match
    # -------------------------
    def match(self, query):
        if not self.faq_questions:
            return None, {
                "tfidf": 0.0,
                "sbert": 0.0,
                "fuzzy": 0.0,
                "combined": 0.0
            }

        tfidf = self._tfidf_similarity(query)
        sbert = self._sbert_similarity(query)
        fuzzy = self._fuzzy_similarity(query)

        combined = (
            self.weights["tfidf"] * tfidf +
            self.weights["sbert"] * sbert +
            self.weights["fuzzy"] * fuzzy
        )

        best_idx = int(np.argmax(combined))

        return best_idx, {
            "tfidf": float(tfidf[best_idx]),
            "sbert": float(sbert[best_idx]),
            "fuzzy": float(fuzzy[best_idx]),
            "combined": float(combined[best_idx])
        }
