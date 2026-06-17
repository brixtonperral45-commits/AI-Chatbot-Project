#!/usr/bin/env python
"""
Simple script to upload and process PDF files for the PCDS chatbot
"""

import os
import sys
import shutil
from pathlib import Path

def main():
    print("📄 PCDS Chatbot PDF Upload Tool")
    print("=" * 40)

    # Get the project directory
    project_dir = Path(__file__).parent
    pdf_dir = project_dir / "pdf_documents"

    print(f"PDF upload directory: {pdf_dir.absolute()}")

    # Check if directory exists
    if not pdf_dir.exists():
        print("❌ PDF directory not found. Creating it...")
        pdf_dir.mkdir(parents=True)
        print("✅ Created PDF directory")

    # List current PDFs
    existing_pdfs = list(pdf_dir.glob("*.pdf"))
    if existing_pdfs:
        print(f"\n📋 Current PDFs in directory ({len(existing_pdfs)}):")
        for pdf in existing_pdfs:
            size_mb = pdf.stat().st_size / (1024 * 1024)
            print(".2f")
    else:
        print("\n📋 No PDFs currently in directory")

    print("\n📝 Instructions:")
    print("1. Copy your PDF file(s) to the directory above")
    print("2. Run this script again to see the files")
    print("3. Run: python manage.py process_pdfs")
    print("4. The chatbot will then use the PDF content to answer questions")

    print("\n🔧 Available commands:")
    print("- python manage.py process_pdfs --dry-run    (preview what will be processed)")
    print("- python manage.py process_pdfs --clear       (clear existing docs first)")
    print("- python manage.py process_pdfs --category admissions  (set category)")

    # Ask if user wants to open the directory
    response = input("\n❓ Would you like to open the PDF directory? (y/n): ").lower().strip()
    if response in ['y', 'yes']:
        os.startfile(str(pdf_dir))
        print("📂 Opened PDF directory")

    print("\n✅ Ready! Place your PDF files in the directory and run the processing command.")

if __name__ == "__main__":
    main()