"""Lightweight normalization for common Roman Urdu search queries."""

import re

WORD_NORMALIZATION = {
    "kia": "kya",
    "kiya": "kya",
    "kon": "kaun",
    "koun": "kaun",
    "konsi": "kaunsi",
    "konse": "kaunse",
    "konsay": "kaunse",
    "kaisay": "kaise",
    "kesay": "kaise",
    "kese": "kaise",
    "krta": "karta",
    "krti": "karti",
    "krte": "karte",
    "krna": "karna",
    "hy": "hai",
    "hey": "hai",
    "hein": "hain",
    "khidmat": "services",
    "khidmaat": "services",
    "khidmatein": "services",
    "qeemat": "price",
    "keemat": "price",
    "qimat": "price",
    "daam": "price",
    "chhoot": "discount",
    "banata": "develop",
    "banati": "develop",
    "banate": "develop",
    "banatay": "develop",
    "bnata": "develop",
    "bnati": "develop",
    "bnaty": "develop",
}


def normalize_roman_urdu(query: str) -> str:
    if not isinstance(query, str):
        raise TypeError("query must be a string")

    words = re.findall(r"[a-zA-Z0-9]+", query.lower())
    normalized_words = [
        WORD_NORMALIZATION.get(word.lower(), word)
        for word in words
    ]

    return " ".join(normalized_words)
