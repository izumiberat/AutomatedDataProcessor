import streamlit as st
import os
from dotenv import load_dotenv
from utils.pdf_processor import extract_text_from_pdf, validate_pdf_text
from services.openai_client import OpenAIClient
import pandas as pd
from datetime import datetime

# Load environment variables
load_dotenv()

def initialize_session_state():
    """Initialize session state variables"""
    if 'processed_data' not in st.session_state:
        st.session_state.processed_data = []
    if 'uploaded_files' not in st.session_state:
        st.session_state.uploaded_files = []

def setup_page_config():
    """Configure the Streamlit page"""
    st.set_page_config(
        page_title="Automated Data Processor",
        page_icon="🧾",
        layout="wide",
        initial_sidebar_state="expanded"
    )

def process_invoices(uploaded_files):
    """Process all uploaded invoices and extract data"""
    if not uploaded_files:
        st.warning("📝 Please upload at least one PDF file.")
        return
    
    # Initialize the OpenAI client
    with st.spinner("🔄 Initializing AI client..."):
        ai_client = OpenAIClient()
    
    if not ai_client.api_key:
        return
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    processed_invoices = []
    
    for i, uploaded_file in enumerate(uploaded_files):
        status_text.text(f"🔍 Processing {uploaded_file.name}... ({i+1}/{len(uploaded_files)})")
        
        # Extract text from PDF
        with st.spinner("Extracting text from PDF..."):
            pdf_text = extract_text_from_pdf(uploaded_file)
        
        if not pdf_text:
            st.error(f"❌ Could not extract text from {uploaded_file.name}. It might be a scanned image.")
            continue
        
        if not validate_pdf_text(pdf_text):
            st.warning(f"⚠️ Little text found in {uploaded_file.name}. It might be image-based.")
        
        # Extract data using AI
        with st.spinner("Analyzing invoice with AI..."):
            invoice_data = ai_client.extract_invoice_data(pdf_text)
        
        if invoice_data:
            invoice_data['file_name'] = uploaded_file.name
            invoice_data['processed_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            processed_invoices.append(invoice_data)
            st.success(f"✅ Successfully processed {uploaded_file.name}")
        else:
            st.error(f"❌ Failed to process {uploaded_file.name}")
        
        # Update progress
        progress_bar.progress((i + 1) / len(uploaded_files))
    
    status_text.text("✅ Processing complete!")
    
    # Update session state
    if processed_invoices:
        st.session_state.processed_data = processed_invoices
        display_results(processed_invoices)

def display_results(processed_data):
    """Display the processed results and download options"""
    st.header("📊 Processing Results")
    
    # Create DataFrame for display
    df = pd.DataFrame(processed_data)
    st.dataframe(df, use_container_width=True)
    
    # Download options
    st.header("💾 Download Results")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # CSV download
        csv_data = df.to_csv(index=False)
        st.download_button(
            label="📥 Download as CSV",
            data=csv_data,
            file_name=f"processed_invoices_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    
    with col2:
        # JSON download
        json_data = df.to_json(orient='records', indent=2)
        st.download_button(
            label="📥 Download as JSON",
            data=json_data,
            file_name=f"processed_invoices_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )

def main():
    setup_page_config()
    initialize_session_state()
    
    # Main UI
    st.title("🧾 Automated Data Processor")
    st.markdown("""
    Upload invoice PDFs and automatically extract key fields like:
    - **Vendor Name**
    - **Invoice Number** 
    - **Total Amount**
    - **Invoice Date**
    """)
    
    # File upload section
    st.header("1. Upload Invoices")
    uploaded_files = st.file_uploader(
        "Choose PDF files",
        type="pdf",
        accept_multiple_files=True,
        help="Upload one or more invoice PDFs"
    )
    
    if uploaded_files:
        st.session_state.uploaded_files = uploaded_files
        st.success(f"✅ {len(uploaded_files)} file(s) uploaded successfully!")
        
        # Show processing button
        if st.button("🚀 Process Invoices", type="primary"):
            process_invoices(uploaded_files)

if __name__ == "__main__":
    main()