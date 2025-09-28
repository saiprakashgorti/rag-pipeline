import re
from typing import List
from nltk.tokenize import sent_tokenize

WHITE_SPACE_REGEX = re.compile(r"\s+")
SENTENCE_BOUNDARY_REGEX = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'])")

def normalize_whitespace(text: str) -> str:
    # example: text = "Hello\u00a0World" -> "Hello World"
    text = text.replace("\u00a0", " ")
    return WHITE_SPACE_REGEX.sub(" ", text).strip()

def split_paragraphs(text: str) -> List[str]:
    # example: text = "Hello\n\nWorld" -> ["Hello", "World"]
    return [p for p in text.split("\n\n") if p.strip()]

def split_sentences(text: str) -> List[str]:
    # example: text = "Hello. World!" -> ["Hello.", "World!"]
    try:
        sents = sent_tokenize(text)
        return [s.strip() for s in sents if s.strip()]
    except Exception as e:
        sents = re.split(SENTENCE_BOUNDARY_REGEX, text)
        return [s.strip() for s in sents if s.strip()]
    
