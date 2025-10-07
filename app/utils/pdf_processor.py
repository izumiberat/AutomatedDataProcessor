import pypdf
from io import BytesIO
import streamlit as st

def extract_text_from_pdf(uploaded_file):
    """
    Extracts text from an uploaded PDF file.
    
    Args:
        uploaded_file: A Streamlit UploadedFile object
    
    Returns:
        str: The extracted text from the PDF
    """
    try:
        # Create a PDF reader object
        pdf_reader = pypdf.PdfReader(uploaded_file)
        
        # Extract text from each page
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        
        return text.strip()
    
    except Exception as e:
        st.error(f"Error extracting text from PDF: {str(e)}")
        return None

def validate_pdf_text(text):
    """
    Basic validation to ensure useful text was extracted.
    
    Args:
        text (str): The extracted text
        
    Returns:
        bool: True if text appears valid
    """
    if not text:
        return False
    
    # Check if we have a reasonable amount of text
    if len(text.strip()) < 10:
        return False
    
    # Check for common invoice keywords as a basic validation
    invoice_keywords = ['invoice', 'total', 'date', 'amount', '$']
    text_lower = text.lower()
    has_keywords = any(keyword in text_lower for keyword in invoice_keywords)
    
    return has_keywords