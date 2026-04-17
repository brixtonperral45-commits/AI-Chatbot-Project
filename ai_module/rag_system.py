"""
PCDS RAG (Retrieval-Augmented Generation) System
Uses ChromaDB for document storage and retrieval
"""

import os
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class PCDSRAGSystem:
    """
    RAG system for PCDS chatbot using ChromaDB and sentence transformers
    """

    def __init__(self, persist_directory: str = "./chroma_db", collection_name: str = "pcds_documents"):
        """
        Initialize the RAG system

        Args:
            persist_directory: Directory to store ChromaDB data
            collection_name: Name of the ChromaDB collection
        """
        self.persist_directory = persist_directory
        self.collection_name = collection_name

        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False)
        )

        # Initialize embedding model
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

        # Get or create collection
        try:
            self.collection = self.client.get_collection(name=collection_name)
        except Exception:
            self.collection = self.client.create_collection(name=collection_name)

        logger.info(f"RAG system initialized with collection: {collection_name}")

    def add_document(self, content: str, metadata: Dict[str, Any] = None) -> str:
        """
        Add a single document to the RAG system

        Args:
            content: The document content
            metadata: Optional metadata for the document

        Returns:
            Document ID
        """
        # Generate embedding for the content
        embedding = self.embedding_model.encode(content).tolist()

        # Generate unique ID
        doc_id = f"doc_{len(self.collection.get()['ids']) + 1}"

        # Add to collection
        self.collection.add(
            embeddings=[embedding],
            documents=[content],
            metadatas=[metadata or {}],
            ids=[doc_id]
        )

        logger.info(f"Added document: {doc_id}")
        return doc_id

    def add_documents_batch(self, documents: List[Dict[str, Any]]) -> int:
        """
        Add multiple documents to the RAG system

        Args:
            documents: List of document dicts with 'content' and optional 'metadata'

        Returns:
            Number of documents added
        """
        embeddings = []
        contents = []
        metadatas = []
        ids = []

        for i, doc in enumerate(documents):
            content = doc['content']
            metadata = doc.get('metadata', {})

            # Generate embedding
            embedding = self.embedding_model.encode(content).tolist()

            embeddings.append(embedding)
            contents.append(content)
            metadatas.append(metadata)
            ids.append(f"doc_{len(self.collection.get()['ids']) + i + 1}")

        # Add batch to collection
        self.collection.add(
            embeddings=embeddings,
            documents=contents,
            metadatas=metadatas,
            ids=ids
        )

        logger.info(f"Added {len(documents)} documents to RAG system")
        return len(documents)

    def search_documents(self, query: str, n_results: int = 3) -> List[Dict[str, Any]]:
        """
        Search for relevant documents

        Args:
            query: Search query
            n_results: Number of results to return

        Returns:
            List of relevant documents with metadata and scores
        """
        # Generate query embedding
        query_embedding = self.embedding_model.encode(query).tolist()

        # Search collection
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            include=['documents', 'metadatas', 'distances']
        )

        # Format results
        formatted_results = []
        if results['documents'] and results['documents'][0]:
            for i, doc in enumerate(results['documents'][0]):
                # Convert cosine distance to similarity score (0-2 range, lower is better)
                distance = results['distances'][0][i] if results['distances'] else 0
                relevance_score = 1 - (distance / 2)  # Convert to 0-1 range where 1 is best match

                formatted_results.append({
                    'content': doc,
                    'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                    'relevance_score': relevance_score,
                    'distance': distance
                })

        return formatted_results

    def retrieve_context(self, query: str, max_length: int = 1000) -> str:
        """
        Retrieve relevant context for a query

        Args:
            query: Search query
            max_length: Maximum context length

        Returns:
            Concatenated relevant context
        """
        results = self.search_documents(query, n_results=3)

        if not results:
            return ""

        # Combine relevant content
        context_parts = []
        total_length = 0

        for result in results:
            content = result['content']
            if total_length + len(content) > max_length:
                # Truncate if too long
                remaining = max_length - total_length
                content = content[:remaining]
                context_parts.append(content)
                break
            else:
                context_parts.append(content)
                total_length += len(content)

        return "\n\n".join(context_parts)

    def clear_all_documents(self):
        """Clear all documents from the collection"""
        try:
            self.client.delete_collection(name=self.collection_name)
            self.collection = self.client.create_collection(name=self.collection_name)
            logger.info("Cleared all documents from RAG system")
        except Exception as e:
            logger.error(f"Error clearing documents: {e}")

    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the RAG system"""
        try:
            data = self.collection.get()
            return {
                'total_chunks': len(data['ids']) if data['ids'] else 0,
                'has_documents': len(data['ids']) > 0 if data['ids'] else False,
                'persist_directory': self.persist_directory,
                'collection_name': self.collection_name,
                'embedding_model': 'all-MiniLM-L6-v2'
            }
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            return {
                'total_chunks': 0,
                'has_documents': False,
                'persist_directory': self.persist_directory,
                'collection_name': self.collection_name,
                'embedding_model': 'all-MiniLM-L6-v2',
                'error': str(e)
            }