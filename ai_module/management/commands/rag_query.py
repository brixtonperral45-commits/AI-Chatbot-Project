"""
Django management command to test RAG queries with PCDS data
"""

from django.core.management.base import BaseCommand
from ai_module.rag_system import PCDSRAGSystem

class Command(BaseCommand):
    help = 'Test RAG system with PCDS-related queries'

    def add_arguments(self, parser):
        parser.add_argument('query', type=str, help='Search query about PCDS')
        parser.add_argument('--results', type=int, default=3, help='Number of results to show')

    def handle(self, *args, **options):
        query = options['query']
        n_results = options['results']

        rag = PCDSRAGSystem()
        stats = rag.get_stats()

        if not stats['has_documents']:
            self.stdout.write(self.style.WARNING(
                "No documents loaded! Run 'python manage.py rag_init' first."
            ))
            return

        self.stdout.write(f"\n🔍 Searching PCDS documents for: {query}")
        self.stdout.write("=" * 70)

        results = rag.search_documents(query, n_results)

        if results:
            for i, result in enumerate(results, 1):
                self.stdout.write(f"\n📄 Result {i}:")
                self.stdout.write(f"   Source: {result['metadata'].get('title', 'PCDS Document')}")
                self.stdout.write(f"   Category: {result['metadata'].get('category', 'General')}")
                self.stdout.write(f"   Relevance: {result['relevance_score']:.2%} (distance: {result.get('distance', 0):.4f})")
                self.stdout.write(f"\n   Content:")
                self.stdout.write(f"   {result['content'][:500]}...")
                self.stdout.write("\n" + "-" * 70)
        else:
            self.stdout.write("❌ No results found. Try rephrasing your question.")