"""Light wrapper for calling an LLM service (e.g., Ollama)."""

import requests
import json
import logging
from django.conf import settings
from typing import Optional, Dict, Any
import time

logger = logging.getLogger(__name__)

class OllamaClient:
    def __init__(self, base_url: str = None, model: str = None):
        self.base_url = base_url or settings.OLLAMA_BASE_URL
        self.model = model or settings.OLLAMA_MODEL
        self.timeout = getattr(settings, 'OLLAMA_TIMEOUT', 120)  # seconds
        self.max_retries = 3
        self.retry_delay = 1  # seconds

    def check_connection(self) -> bool:
        """Check if Ollama is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False

    def generate_response(self, prompt: str, context: str = "", 
                         temperature: float = 0.7, max_tokens: int = 500) -> Dict[str, Any]:
        """
        Generate response using Ollama with retry logic
        """
        # Prepare the prompt with context
        system_prompt = """You are a helpful school assistant for PCDS (Polytechnic College of Davao Del Sur). 
        Provide accurate, concise, and helpful responses to students, teachers, and staff.
        For tuition-related questions, give an estimate in Philippine pesos, with a range of about ₱20,000 to ₱30,000 per semester for undergraduates (not official), and note that actual fees may vary.
        If you don't know the answer, politely say so and suggest they contact the appropriate office."""

        full_prompt = f"""System: {system_prompt}

Context from school documents:
{context if context else "No specific context provided."}

User question: {prompt}

Please provide a helpful response:"""

        # Prepare request payload
        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
                "top_k": 40,
                "top_p": 0.9
            }
        }

        # Attempt request with retries
        for attempt in range(self.max_retries):
            try:
                logger.info(f"Sending request to Ollama (attempt {attempt + 1})")

                response = requests.post(
                    f"{self.base_url}/api/generate",
                    json=payload,
                    timeout=self.timeout
                )

                if response.status_code == 200:
                    result = response.json()
                    return {
                        'success': True,
                        'response': result.get('response', ''),
                        'model': self.model,
                        'total_duration': result.get('total_duration', 0),
                        'from_cache': False
                    }
                else:
                    logger.error(f"Ollama returned status {response.status_code}: {response.text}")

            except requests.exceptions.ConnectionError:
                logger.error(f"Connection error (attempt {attempt + 1})")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (attempt + 1))
                continue

            except requests.exceptions.Timeout:
                logger.error(f"Timeout error (attempt {attempt + 1})")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (attempt + 1))
                continue

            except Exception as e:
                logger.error(f"Unexpected error: {str(e)}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (attempt + 1))
                continue

        # All retries failed
        return {
            'success': False,
            'response': "I'm having trouble connecting to the AI service. Please try again later or contact the IT support.",
            'error': 'All connection attempts failed',
            'from_cache': False
        }

    def stream_response(self, prompt: str, context: str = ""):
        """Stream response for real-time output"""
        full_prompt = f"""Context: {context}\n\nQuestion: {prompt}\n\nAnswer:"""

        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "stream": True
        }

        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                stream=True,
                timeout=self.timeout
            )

            for line in response.iter_lines():
                if line:
                    json_line = json.loads(line)
                    yield json_line.get('response', '')

        except Exception as e:
            logger.error(f"Streaming error: {str(e)}")
            yield "Error generating response."

class DocumentRetriever:
    """Retrieve relevant documents for RAG (Retrieval Augmented Generation)"""

    def __init__(self):
        self.documents = []
        self.load_documents()

    def load_documents(self):
        """Load school documents into memory"""
        # This would be replaced with actual document loading logic
        # For now, we'll use sample data
        self.documents = [
            {
                'title': 'School Calendar',
                'content': 'The academic year starts in August and ends in May...',
                'keywords': ['calendar', 'schedule', 'academic year']
            },
            {
                'title': 'Admission Requirements',
                'content': 'To enroll at PCDS, you need to submit...',
                'keywords': ['admission', 'enroll', 'requirements']
            },
            # Add more documents as needed
        ]

    def retrieve_relevant_context(self, query: str, max_docs: int = 3) -> str:
        """
        Retrieve relevant documents based on keyword matching
        This is a simple implementation - for production, use embeddings and vector search
        """
        query_words = set(query.lower().split())
        relevant_docs = []

        for doc in self.documents:
            # Simple keyword matching
            doc_keywords = set(doc['keywords'])
            if query_words & doc_keywords:  # Intersection
                relevant_docs.append(doc)

        # Limit number of documents
        relevant_docs = relevant_docs[:max_docs]

        # Combine into context
        context_parts = []
        for doc in relevant_docs:
            context_parts.append(f"From {doc['title']}: {doc['content']}")

        return "\n\n".join(context_parts)