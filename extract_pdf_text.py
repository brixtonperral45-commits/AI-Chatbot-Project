#!/usr/bin/env python3
"""
Script to extract text from PDF files for review
"""

import os
import sys

def extract_pdf_text(pdf_path):
    """Extract text from PDF using different methods"""
    try:
        # Try using PyPDF2 first
        try:
            import PyPDF2
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                return text
        except ImportError:
            print("PyPDF2 not available, trying pdfplumber...")
        
        # Try pdfplumber
        try:
            import pdfplumber
            with pdfplumber.open(pdf_path) as pdf:
                text = ""
                for page in pdf.pages:
                    text += page.extract_text() + "\n"
                return text
        except ImportError:
            print("pdfplumber not available, trying textract...")
        
        # Try textract
        try:
            import textract
            text = textract.process(pdf_path).decode('utf-8')
            return text
        except ImportError:
            print("textract not available")
            
    except Exception as e:
        print(f"Error extracting text from {pdf_path}: {e}")
        return None

def main():
    pdf_dir = "pdf_documents"
    output_dir = "extracted_text"
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Process each PDF
    for filename in os.listdir(pdf_dir):
        if filename.endswith('.pdf'):
            pdf_path = os.path.join(pdf_dir, filename)
            print(f"Processing {filename}...")
            
            text = extract_pdf_text(pdf_path)
            if text:
                # Save extracted text
                output_file = os.path.join(output_dir, filename.replace('.pdf', '.txt'))
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(text)
                print(f"Extracted text saved to {output_file}")
            else:
                print(f"Failed to extract text from {filename}")

if __name__ == "__main__":
    main()
