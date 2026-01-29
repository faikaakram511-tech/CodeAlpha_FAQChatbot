"""
NLP Preprocessing Module
Handles text cleaning, normalization and tokenization

Author: CodeAlpha Internship Project
"""

import nltk
import string
import re
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer


class TextPreprocessor:
    """
    Robust and deployment-safe text preprocessing class
    """

    def __init__(self):
        self._download_nltk_data()

        self.lemmatizer = WordNetLemmatizer()

        # Stopwords (keep question intent words)
        self.stop_words = set(stopwords.words("english")) - {
            "how", "what", "when", "where", "why", "who"
        }

        self.punctuation = string.punctuation

    # -----------------------------
    # NLTK downloads (SAFE)
    # -----------------------------
    def _download_nltk_data(self):
        packages = {
            "punkt": "tokenizers/punkt",
            "stopwords": "corpora/stopwords",
            "wordnet": "corpora/wordnet",
            "omw-1.4": "corpora/omw-1.4",
        }

        for pkg, path in packages.items():
            try:
                nltk.data.find(path)
            except LookupError:
                try:
                    nltk.download(pkg, quiet=True)
                except:
                    pass

    # -----------------------------
    # Safe Tokenizer
    # -----------------------------
    def _safe_tokenize(self, text):
        try:
            from nltk.tokenize import word_tokenize
            return word_tokenize(text)
        except:
            return text.split()

    # -----------------------------
    # Main Preprocessing
    # -----------------------------
    def preprocess(self, text):
        if not text or not isinstance(text, str):
            return ""

        text = text.lower()

        # Remove URLs & emails
        text = re.sub(r"http\S+|www\S+|https\S+", "", text)
        text = re.sub(r"\S+@\S+", "", text)

        # Remove punctuation
        text = text.translate(str.maketrans("", "", self.punctuation))

        tokens = self._safe_tokenize(text)

        processed = []
        for word in tokens:
            if word.isalpha() and word not in self.stop_words:
                processed.append(self.lemmatizer.lemmatize(word))

        return " ".join(processed)

    # -----------------------------
    # Keep Numbers Version
    # -----------------------------
    def preprocess_keep_numbers(self, text):
        if not text or not isinstance(text, str):
            return ""

        text = text.lower()
        text = re.sub(r"http\S+|www\S+|https\S+", "", text)
        text = re.sub(r"\S+@\S+", "", text)
        text = text.translate(str.maketrans("", "", self.punctuation))

        tokens = self._safe_tokenize(text)

        processed = []
        for word in tokens:
            if word.isalnum() and word not in self.stop_words:
                if word.isalpha():
                    processed.append(self.lemmatizer.lemmatize(word))
                else:
                    processed.append(word)

        return " ".join(processed)

    # -----------------------------
    # Token list
    # -----------------------------
    def get_tokens(self, text):
        return self.preprocess(text).split()

    # -----------------------------
    # Minimal Clean
    # -----------------------------
    def clean_text_minimal(self, text):
        if not text or not isinstance(text, str):
            return ""

        text = text.lower()
        return " ".join(text.split()).strip()


# -----------------------------
# Test Run
# -----------------------------
if __name__ == "__main__":
    pre = TextPreprocessor()

    tests = [
        "How do I reset my password?",
        "What's the shipping cost for order 50?",
        "I'm having trouble logging in!!!",
        "Email me at test@gmail.com",
        ""
    ]

    for t in tests:
        print("\nOriginal:", t)
        print("Processed:", pre.preprocess(t))
        print("With Numbers:", pre.preprocess_keep_numbers(t))
        print("Tokens:", pre.get_tokens(t))
