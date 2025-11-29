import PyPDF2
from docx import Document
import os
import logging

def extract_text_from_file(file_path):
    """
    Extract text from PDF, DOCX, TXT, or MD files.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    file_extension = os.path.splitext(file_path)[1].lower()
    logging.info(f"Extracting text from {file_extension} file: {file_path}")

    try:
        if file_extension == '.pdf':
            return extract_text_from_pdf(file_path)
        elif file_extension == '.docx':
            return extract_text_from_docx(file_path)
        elif file_extension in ['.txt', '.md']:
            return extract_text_from_txt(file_path)
        else:
            raise ValueError("Unsupported file type. Only PDF, DOCX, TXT, and MD are supported.")
    except Exception as e:
        logging.error(f"Error extracting text from {file_path}: {str(e)}")
        raise

def extract_text_from_pdf(file_path):
    try:
        text = ""
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for i, page in enumerate(pdf_reader.pages):
                page_text = page.extract_text()
                text += page_text
                logging.debug(f"Extracted text from PDF page {i+1}: {len(page_text)} characters")
        logging.info(f"Successfully extracted {len(text)} characters from PDF")
        return text
    except Exception as e:
        logging.error(f"Error extracting text from PDF {file_path}: {str(e)}")
        raise

def extract_text_from_docx(file_path):
    try:
        doc = Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        logging.info(f"Successfully extracted {len(text)} characters from DOCX")
        return text
    except Exception as e:
        logging.error(f"Error extracting text from DOCX {file_path}: {str(e)}")
        raise

def extract_text_from_txt(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            text = file.read()
        logging.info(f"Successfully extracted {len(text)} characters from TXT/MD")
        return text
    except Exception as e:
        logging.error(f"Error extracting text from TXT/MD {file_path}: {str(e)}")
        raise