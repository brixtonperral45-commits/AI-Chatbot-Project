"""
Django management command to process PDF files and add them to the RAG system
"""

import os
import glob
from django.core.management.base import BaseCommand
from django.conf import settings
from ai_module.rag_system import PCDSRAGSystem
from PyPDF2 import PdfReader
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Process PDF files and add them to the RAG system'

    def add_arguments(self, parser):
        parser.add_argument(
            '--pdf-dir',
            type=str,
            default='./pdf_documents',
            help='Directory containing PDF files to process (default: ./pdf_documents)',
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing documents before adding new ones',
        )
        parser.add_argument(
            '--category',
            type=str,
            default='general',
            help='Category for the documents (default: general)',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be processed without actually doing it',
        )

    def extract_text_from_pdf(self, pdf_path):
        """Extract text content from a PDF file"""
        try:
            reader = PdfReader(pdf_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            self.stderr.write(f"Error reading PDF {pdf_path}: {str(e)}")
            return None

    def handle(self, *args, **options):
        pdf_dir = options['pdf_dir']
        category = options['category']
        dry_run = options['dry_run']

        if dry_run:
            self.stdout.write("🔍 DRY RUN MODE - No changes will be made")
            self.stdout.write("=" * 50)

        # Check if PDF directory exists
        if not os.path.exists(pdf_dir):
            self.stderr.write(f"❌ PDF directory '{pdf_dir}' does not exist!")
            self.stderr.write("Please create the directory and place your PDF files there.")
            return

        # Find all PDF files
        pdf_pattern = os.path.join(pdf_dir, "*.pdf")
        pdf_files = glob.glob(pdf_pattern)

        if not pdf_files:
            self.stderr.write(f"❌ No PDF files found in '{pdf_dir}'")
            self.stderr.write("Please place PDF files in the directory and try again.")
            return

        self.stdout.write(f"📄 Found {len(pdf_files)} PDF file(s) to process:")
        for pdf_file in pdf_files:
            self.stdout.write(f"  - {os.path.basename(pdf_file)}")

        if dry_run:
            self.stdout.write("\n✅ Dry run complete. Remove --dry-run to actually process the files.")
            return

        # Initialize RAG system
        self.stdout.write("\n🚀 Initializing RAG system...")
        rag = PCDSRAGSystem()

        if options['clear']:
            self.stdout.write("🧹 Clearing existing documents...")
            rag.clear_all_documents()

        # Process each PDF
        processed_count = 0
        total_chunks = 0

        for pdf_file in pdf_files:
            filename = os.path.basename(pdf_file)
            self.stdout.write(f"\n📖 Processing: {filename}")

            # Extract text from PDF
            text_content = self.extract_text_from_pdf(pdf_file)
            if not text_content:
                self.stderr.write(f"❌ Failed to extract text from {filename}")
                continue

            # Split into chunks (roughly 1000 characters each)
            chunks = self.split_text_into_chunks(text_content, chunk_size=1000)

            # Add each chunk to RAG system
            documents = []
            for i, chunk in enumerate(chunks):
                doc_metadata = {
                    'source': filename,
                    'category': category,
                    'chunk_index': i,
                    'total_chunks': len(chunks),
                    'file_type': 'pdf'
                }
                documents.append({
                    'content': chunk,
                    'metadata': doc_metadata
                })

            # Add to RAG system
            try:
                count = rag.add_documents_batch(documents)
                processed_count += 1
                total_chunks += count
                self.stdout.write(f"✅ Added {count} chunks from {filename}")
            except Exception as e:
                self.stderr.write(f"❌ Failed to add {filename} to RAG: {str(e)}")

        # Show final statistics
        stats = rag.get_stats()
        self.stdout.write("\n" + "=" * 50)
        self.stdout.write("📊 PROCESSING COMPLETE")
        self.stdout.write("=" * 50)
        self.stdout.write(f"PDFs processed: {processed_count}/{len(pdf_files)}")
        self.stdout.write(f"Total chunks added: {total_chunks}")
        self.stdout.write(f"RAG system total chunks: {stats.get('total_chunks', 0)}")

        if processed_count > 0:
            self.stdout.write(self.style.SUCCESS("🎉 PDF processing completed successfully!"))
            self.stdout.write("The chatbot can now use this information to answer questions.")
        else:
            self.stdout.write(self.style.ERROR("❌ No PDFs were successfully processed."))

    def split_text_into_chunks(self, text, chunk_size=1000):
        """Split text into chunks of approximately chunk_size characters"""
        chunks = []
        words = text.split()
        current_chunk = ""

        for word in words:
            if len(current_chunk) + len(word) + 1 <= chunk_size:
                current_chunk += word + " "
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = word + " "

        if current_chunk:
            chunks.append(current_chunk.strip())

        return chunks