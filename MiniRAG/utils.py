import pdfplumber
import docx
import re
import nltk
from nltk.tokenize import sent_tokenize

# Ensure tokenizer
try:
    nltk.data.find("tokenizers/punkt")
except LookupError:
    nltk.download("punkt")


def clean_text(text):
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_pdf(path):
    text = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text.append(t)
    return clean_text("\n".join(text))


def extract_docx(path):
    document = docx.Document(path)
    return clean_text("\n".join(p.text for p in document.paragraphs))


def extract_md(path):
    with open(path, "r", encoding="utf-8") as f:
        return clean_text(f.read())


def chunk_text(text, max_len=500):
    sentences = sent_tokenize(text)
    chunks, current = [], ""

    for sent in sentences:
        if len(current) + len(sent) <= max_len:
            current += " " + sent
        else:
            chunks.append(current.strip())
            current = sent

    if current:
        chunks.append(current.strip())

    return chunks
