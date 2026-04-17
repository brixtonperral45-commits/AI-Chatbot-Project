"""
Django management command to initialize RAG system with REAL PCDS documents
"""

from django.core.management.base import BaseCommand
from ai_module.rag_system import PCDSRAGSystem
from ai_module.sample_documents import load_pcds_documents  # Updated import

class Command(BaseCommand):
    help = 'Initialize RAG system with PCDS school documents'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing documents before loading',
        )
        parser.add_argument(
            '--stats',
            action='store_true',
            help='Show current RAG statistics',
        )

    def handle(self, *args, **options):
        if options['stats']:
            rag = PCDSRAGSystem()
            stats = rag.get_stats()
            self.stdout.write("\n📊 PCDS RAG System Statistics:")
            self.stdout.write("=" * 50)
            self.stdout.write(f"Total document chunks: {stats['total_chunks']}")
            self.stdout.write(f"Has documents: {stats['has_documents']}")
            self.stdout.write(f"Storage location: {stats['persist_directory']}")
            self.stdout.write(f"Embedding model: {stats['embedding_model']}")
            return

        self.stdout.write("🚀 Initializing PCDS RAG System...")
        self.stdout.write("📚 Loading actual PCDS school information...")

        rag = PCDSRAGSystem()

        if options['clear']:
            self.stdout.write("Clearing existing documents...")
            rag.clear_all_documents()

        # Load REAL PCDS documents
        count = load_pcds_documents(rag)

        stats = rag.get_stats()

        self.stdout.write(self.style.SUCCESS(
            f"\n✅ PCDS RAG System Ready!\n"
            f"   Total chunks: {stats['total_chunks']}\n"
            f"   Storage location: {stats['persist_directory']}\n"
            f"\n📖 PCDS Information Loaded:\n"
            f"   • Junior High School (Grades 7-10)\n"
            f"   • Senior High School (Grades 11-12)\n"
            f"   • College Degree Programs (BSIT, BSN, BSRT, Criminology, BSHM)\n"
            f"   • TESDA Programs and NC II Certifications\n"
            f"   • MWSP Sunday High School for working students\n"
        ))

        # Show sample queries
        self.stdout.write("\n📝 Try these test queries:")
        self.stdout.write('   python manage.py rag_query "What programs does PCDS offer?"')
        self.stdout.write('   python manage.py rag_query "What is MWSP?"')
        self.stdout.write('   python manage.py rag_query "What are the Senior High School tracks?"')
        self.stdout.write('   python manage.py rag_query "Does PCDS have BS Nursing?"')
        self.stdout.write('   python manage.py rag_query "What TESDA courses are available?"')