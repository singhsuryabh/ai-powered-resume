import pdfplumber


def extract_text_from_pdf(file) -> str:
    """Extract all text from a PDF file object or path."""
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text.strip()
