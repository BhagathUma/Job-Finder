import pdfplumber
import re

import pdfplumber

def extract_text_from_pdf(uploaded_file):
    text = ""

    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            words = page.extract_words()
            page_text = " ".join(word['text'] for word in words)
            text += page_text + "\n"

    return text.strip()


def clean_text(text):
    """
    Basic cleaning to remove unwanted characters
    and normalize whitespace.
    """
    text = re.sub(r'\s+', ' ', text)  # Remove extra spaces
    text = re.sub(r'\n+', '\n', text)  # Normalize newlines
    text = text.strip()
    return text