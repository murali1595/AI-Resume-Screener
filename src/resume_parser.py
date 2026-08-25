"""
Module for extracting text from PDF and DOCX resume files.
"""

import os
import re
import pymupdf
import docx

def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract clean text content from a PDF file."""
    text = ""
    try:
        doc = pymupdf.open(pdf_path)
        for page in doc:
            page_text = page.get_text("text")
            if page_text:
                text += page_text + "\n"
        doc.close()
    except Exception as e:
        print(f"Error reading PDF {pdf_path}: {e}")
    return clean_extracted_text(text)

def extract_text_from_docx(docx_path: str) -> str:
    """Extract text content from a DOCX file."""
    text = ""
    try:
        doc = docx.Document(docx_path)
        full_text = []
        for para in doc.paragraphs:
            if para.text:
                full_text.append(para.text)
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_text:
                    full_text.append(" | ".join(row_text))
        text = "\n".join(full_text)
    except Exception as e:
        print(f"Error reading DOCX {docx_path}: {e}")
    return clean_extracted_text(text)

def extract_text(file_path_or_stream, file_name: str) -> str:
    """Unified file text extractor accepting file path or stream."""
    ext = os.path.splitext(file_name)[1].lower()
    
    if isinstance(file_path_or_stream, str):
        if ext == ".pdf":
            return extract_text_from_pdf(file_path_or_stream)
        elif ext in [".docx", ".doc"]:
            return extract_text_from_docx(file_path_or_stream)
    else:
        # File stream (e.g. Streamlit UploadedFile)
        bytes_data = file_path_or_stream.read()
        file_path_or_stream.seek(0)
        
        if ext == ".pdf":
            doc = pymupdf.open(stream=bytes_data, filetype="pdf")
            text = ""
            for page in doc:
                text += page.get_text("text") + "\n"
            doc.close()
            return clean_extracted_text(text)
        elif ext in [".docx", ".doc"]:
            import io
            doc = docx.Document(io.BytesIO(bytes_data))
            full_text = [p.text for p in doc.paragraphs if p.text]
            return clean_extracted_text("\n".join(full_text))
            
    return ""

def clean_extracted_text(text: str) -> str:
    """Clean raw extracted text from resume files."""
    if not text:
        return ""
    # Replace multiple spaces/newlines
    text = re.sub(r'\r\n|\r', '\n', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'[ \t]{2,}', ' ', text)
    return text.strip()
