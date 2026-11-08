import io
import re
from typing import Union, BinaryIO

def clean_extracted_text(text: str) -> str:
    """Normalize extracted text by removing null bytes, repeated newlines, and trailing spaces."""
    if not text:
        return ""
    text = text.replace("\x00", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    return text.strip()

def extract_text_from_pdf(source: Union[str, bytes, BinaryIO]) -> str:
    """Extract text from a PDF file path, raw bytes, or stream."""
    try:
        from pypdf import PdfReader
    except ImportError:
        raise ImportError(
            "The 'pypdf' package is required to parse PDF files. Run 'pip install pypdf' to install it."
        )

    if isinstance(source, bytes):
        stream = io.BytesIO(source)
    elif isinstance(source, str):
        stream = open(source, "rb")
    else:
        stream = source

    reader = PdfReader(stream)
    pages_text = []
    for i, page in enumerate(reader.pages):
        page_text = page.extract_text() or ""
        if page_text.strip():
            pages_text.append(page_text.strip())

    if isinstance(source, str) and not stream.closed:
        stream.close()

    return clean_extracted_text("\n\n".join(pages_text))

def extract_text_from_docx(source: Union[str, bytes, BinaryIO]) -> str:
    """Extract text from a DOCX file path, raw bytes, or stream."""
    try:
        import docx
    except ImportError:
        raise ImportError(
            "The 'python-docx' package is required to parse DOCX files. Run 'pip install python-docx' to install it."
        )

    if isinstance(source, bytes):
        stream = io.BytesIO(source)
    elif isinstance(source, str):
        stream = source
    else:
        stream = source

    doc = docx.Document(stream)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return clean_extracted_text("\n".join(paragraphs))

def extract_text(file_content: Union[str, bytes, BinaryIO], filename: str = "") -> str:
    """Extract plain text from various formats based on filename extension."""
    lower_name = filename.lower()
    
    if lower_name.endswith(".pdf"):
        return extract_text_from_pdf(file_content)
    elif lower_name.endswith(".docx"):
        return extract_text_from_docx(file_content)
    elif isinstance(file_content, bytes):
        try:
            return clean_extracted_text(file_content.decode("utf-8"))
        except UnicodeDecodeError:
            return clean_extracted_text(file_content.decode("latin-1", errors="ignore"))
    elif isinstance(file_content, str):
        return clean_extracted_text(file_content)
    else:
        # File-like object
        content = file_content.read()
        if isinstance(content, bytes):
            return clean_extracted_text(content.decode("utf-8", errors="ignore"))
        return clean_extracted_text(str(content))
