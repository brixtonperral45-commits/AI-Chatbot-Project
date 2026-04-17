"""Light wrapper for calling an LLM service (e.g., Ollama)."""

import requests
import json
import logging
from django.conf import settings
from typing import Optional, Dict, Any
import time

logger = logging.getLogger(__name__)

class OllamaClient:
    def __init__(self, base_url: str = None, model: str = None, use_rag: bool = False):
        self.base_url = base_url or settings.OLLAMA_BASE_URL
        self.model = model or settings.OLLAMA_MODEL
        self.timeout = getattr(settings, 'OLLAMA_TIMEOUT', 120)  # seconds
        self.max_retries = 3
        self.retry_delay = 1  # seconds
        self.use_rag = use_rag

        # Initialize RAG system if enabled
        self.fallback_retriever = None
        if self.use_rag:
            try:
                from .rag_system import PCDSRAGSystem
                self.rag_system = PCDSRAGSystem()
                self._populate_rag_system()
                logger.info("RAG system initialized and populated for Ollama client")
            except Exception as e:
                logger.warning(f"RAG system not available: {e}")
                self.rag_system = None
                # Fallback to simple local document retriever when ChromaDB isn't available
                try:
                    self.fallback_retriever = DocumentRetriever()
                    logger.info("Initialized fallback DocumentRetriever for RAG-like context")
                except Exception as ee:
                    logger.warning(f"Fallback retriever not available: {ee}")
                    self.fallback_retriever = None
        else:
            self.rag_system = None

    def _populate_rag_system(self):
        """Populate the RAG system with PCDS documents"""
        if not self.rag_system:
            logger.warning("RAG system not available for population")
            return

        try:
            # Clear existing documents first
            self.rag_system.clear_all_documents()
            logger.info("Cleared existing RAG documents")

            # PCDS documents
            documents = [
                {
                    'content': 'PCDS High School Admission Requirements: To enroll in Junior High School (JHS) or Senior High School (SHS), applicants need to submit Form 138 (Report Card), Birth Certificate, and 4x6 passport-size pictures. No entrance examination is required.',
                    'metadata': {'category': 'admission', 'level': 'high_school', 'type': 'requirements'}
                },
                {
                    'content': 'PCDS College Admission Requirements: To enroll in undergraduate programs, applicants need to submit High School Card or Diploma, Good Moral Certificate, Birth Certificate, and 4x6 passport-size pictures. No GPA requirements, entrance examinations, or interviews are needed.',
                    'metadata': {'category': 'admission', 'level': 'college', 'type': 'requirements'}
                },
                {
                    'content': 'PCDS Registration Fees: JHS/SHS Regular Program PHP 1,700, MWSP JHS PHP 1,350, MWSP SHS PHP 600, College Regular Program PHP 1,500. These are one-time registration fees only.',
                    'metadata': {'category': 'fees', 'type': 'registration'}
                },
                {
                    'content': 'PCDS Academic Programs: Junior High School (Grades 7-10), Senior High School (Grades 11-12), College programs including BSIT (Information Technology), BSN (Nursing), BSRT (Radiologic Technology), BS Criminology, BSHM (Hospitality Management), and DHRT (Hotel and Restaurant Technology).',
                    'metadata': {'category': 'academics', 'type': 'programs'}
                },
                {
                    'content': 'PCDS Contact Information: Email info@pcds.edu.ph, Phone +63 2 123-4567, Website www.pcds.edu.ph, Main campus located in Davao City, Philippines.',
                    'metadata': {'category': 'contact', 'type': 'information'}
                }
            ]

            # Add documents to RAG system
            result = self.rag_system.add_documents_batch(documents)
            logger.info(f"Successfully added {len(documents)} documents to RAG system")
            
            # Verify documents were added
            stats = self.rag_system.get_stats()
            logger.info(f"RAG system now has {stats.get('total_chunks', 0)} documents")
            
        except Exception as e:
            logger.error(f"Error populating RAG system: {str(e)}")
            import traceback
            logger.error(f"RAG population traceback: {traceback.format_exc()}")

    def check_connection(self) -> bool:
        """Check if Ollama is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False

    def generate_response(self, prompt: str, context: str = "", 
                         temperature: float = 0.2, max_tokens: int = 300) -> Dict[str, Any]:
        """
        Generate response using Ollama with retry logic and optional RAG
        """
        # Get context from RAG if available
        rag_context = ""
        used_rag = False
        has_documents = False
        document_count = 0

        if self.rag_system and self.use_rag:
            try:
                # Retrieve context (smaller size for faster response)
                rag_context = self.rag_system.retrieve_context(prompt, max_length=500)
                stats = self.rag_system.get_stats()
                used_rag = True
                has_documents = stats.get('has_documents', False)
                document_count = stats.get('total_chunks', 0)

                logger.info(f"RAG retrieved {len(rag_context)} chars of context for query: '{prompt}'")
                if rag_context:
                    logger.info(f"RAG context preview: {rag_context[:200]}...")
                else:
                    logger.warning("RAG found no relevant context for query")
            except Exception as e:
                logger.error(f"RAG retrieval error: {e}")
                used_rag = False
        elif self.use_rag and self.fallback_retriever:
            try:
                rag_context = self.fallback_retriever.retrieve_relevant_context(prompt)
                has_documents = bool(rag_context)
                document_count = 1 if rag_context else 0
                logger.warning("RAG unavailable; using fallback DocumentRetriever for context")
                if rag_context:
                    logger.info(f"Fallback context preview: {rag_context[:200]}...")
                else:
                    logger.warning("Fallback retriever found no relevant context")
            except Exception as e:
                logger.error(f"Fallback retriever error: {e}")
                rag_context = ""
                has_documents = False
                document_count = 0

        # Combine provided context with RAG context
        full_context = context
        if rag_context:
            if full_context:
                full_context += "\n\n" + rag_context
            else:
                full_context = rag_context

        # Prepare the prompt with PCDS information
        system_prompt = """You are a PCDS school assistant. You ONLY answer questions about PCDS fees, admissions, courses, and school information.

CRITICAL INFORMATION - ONLY USE THIS:
- HIGH SCHOOL ADMISSION: Form 138 (Report Card), Birth Certificate, 4x6 pictures. NO entrance exam, NO GPA requirements, NO interviews.
- COLLEGE ADMISSION: High School Card/Diploma, Good Moral Certificate, Birth Certificate, 4x6 pictures. NO entrance exam, NO GPA requirements, NO interviews.
- FEES: JHS/SHS Regular PHP 1,700, MWSP JHS PHP 1,350, SHS PHP 600, College PHP 1,500
- PROGRAMS: JHS, SHS, BSIT, BSN, BSRT, BS Criminology, BSHM, DHRT

ABSOLUTELY FORBIDDEN - NEVER MENTION:
- GPA requirements
- Entrance examinations
- Interviews
- Any requirements not listed above

CRITICAL RULES:
1. Only answer questions about PCDS and enrolled students
2. If you are NOT certain about something, say: "I'm sorry, I don't have information about that. Please contact the PCDS office or support@pcds.edu.ph"
3. Do NOT make up or guess information - stick ONLY to the facts above
4. Do NOT use general knowledge about schools - only use PCDS-specific information
5. If asked about admission requirements, ONLY mention the documents listed above
6. Only use the exact fees provided above - never vary them"""

        full_prompt = f"""System: {system_prompt}

User question: {prompt}

{f"Context available: {full_context[:200]}..." if full_context else "No additional context available."}

Instructions: Answer ONLY if you are certain. If unsure, refuse to answer. Keep response concise.

For enrollment/admission questions, use EXACTLY this format:
**For High School Applicants:**
- Form 138 (Report Card)
- Birth Certificate
- Passport-size pictures

**For College Applicants:**
- High School Card or Diploma
- Good Moral Certificate
- Birth Certificate
- Passport-size pictures

Do NOT add any other requirements. Do NOT mention GPA, exams, or interviews.
Response:"""

        # Prepare request payload with strict settings for RAG accuracy
        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "stream": False,
            "options": {
                "temperature": 0.0,  # Set to 0 for maximum consistency
                "num_predict": 150,
                "top_k": 10,  # More focused responses
                "top_p": 0.1,  # More focused responses
                "repeat_penalty": 1.2  # Reduce repetition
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
                    ai_response_text = result.get('response', '')
                    
                    # Validate response to prevent hallucinations
                    validated_response = self._validate_response(ai_response_text, prompt, full_context)
                    
                    return {
                        'success': True,
                        'response': validated_response,
                        'model': self.model,
                        'total_duration': result.get('total_duration', 0),
                        'from_cache': False,
                        'used_rag': used_rag,
                        'has_documents': has_documents,
                        'document_count': document_count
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

        # All retries failed - provide fallback response based on context
        fallback_response = self._generate_fallback_response(prompt, full_context)
        return {
            'success': True,
            'response': fallback_response,
            'model': 'fallback',
            'total_duration': 0,
            'from_cache': False,
            'used_rag': used_rag,
            'has_documents': has_documents,
            'document_count': document_count,
            'fallback_mode': True
        }

    def _validate_response(self, response: str, prompt: str, context: str) -> str:
        """
        Validate AI response to prevent hallucinations.
        If response seems uncertain or hallucinated, return safer alternative.
        """
        response_lower = response.lower()
        prompt_lower = prompt.lower()
        
        # Known correct information for validation
        correct_fees = ['1,700', '1,350', '600', '1,500']
        correct_docs = ['form 138', 'birth certificate', 'good moral']
        
        # Check 1: If response explicitly says it doesn't know - keep it (good behavior)
        if any(phrase in response_lower for phrase in ["i don't have", "i'm sorry, i don't", "i don't know", "i'm not certain", "i cannot", "i can't", "unclear", "not sure"]):
            logger.info("Response appropriately refused to answer uncertain question")
            return response
        
        # Check 2: Detect hallucinated fees (making up different numbers)
        if any(word in prompt_lower for word in ['fee', 'tuition', 'cost', 'price']):
            has_correct_fee = any(fee in response for fee in correct_fees)
            # Check if response mentions PHP prices that aren't in our known list
            import re
            php_amounts = re.findall(r'PHP\s*[\d,]+', response)
            has_wrong_fee = False
            for amount in php_amounts:
                if not any(fee in amount for fee in correct_fees):
                    has_wrong_fee = True
                    logger.warning(f"Detected potential hallucinated fee: {amount}")
                    break
            
            if not has_correct_fee or has_wrong_fee:
                logger.warning("Response contains incorrect fee information, replacing with safe response")
                return """I'm sorry, I don't have complete information about that. Here are the standard registration fees at PCDS:

**High School (JHS/SHS)**
- Regular Program: PHP 1,700
- MWSP JHS: PHP 1,350
- SHS: PHP 600

**College Program**
- Regular Program: PHP 1,500

For other fees, please contact the Finance Office directly."""
        
        # Check 3: Detect hallucinated admission documents
        if any(word in prompt_lower for word in ['admission', 'apply', 'requirement', 'document', 'enroll', 'enrollment']):
            has_known_docs = any(doc in response_lower for doc in correct_docs)
            
            # Check for hallucinated requirements that PCDS doesn't have
            hallucinated_terms = ['gpa', 'grade point average', 'entrance exam', 'entrance examination', 'interview', 'entrance test', 'exam results', 'test results']
            has_hallucinated_terms = any(term in response_lower for term in hallucinated_terms)
            
            if has_hallucinated_terms:
                logger.warning("Response contains hallucinated admission requirements (GPA, exams, interviews)")
                return """I'm sorry, I'm not completely certain about all requirements. Here's what I know:

**For High School Applicants:**
- Form 138 (Report Card)
- Birth Certificate
- Passport-size pictures

**For College Applicants:**
- High School Card or Diploma
- Good Moral Certificate
- Birth Certificate

Please visit the Admissions Office for complete information."""
            
            if not has_known_docs and len(response) > 100:
                # Response about requirements but no known docs mentioned
                logger.warning("Response about admission lacks known required documents")
                return """I'm sorry, I'm not completely certain about all requirements. Here's what I know:

**For High School Applicants:**
- Form 138 (Report Card)
- Birth Certificate
- Passport-size pictures

**For College Applicants:**
- High School Card or Diploma
- Good Moral Certificate
- Birth Certificate

Please visit the Admissions Office for complete information."""
        
        # Check 4: If response is too vague or evasive about PCDS-specific questions
        if ('i think' in response_lower or 'maybe' in response_lower or 'possibly' in response_lower) and any(word in prompt_lower for word in ['pcds', 'fee', 'admission', 'registration']):
            logger.warning("Response is uncertain about PCDS topic - replacing with refusal")
            return "I'm sorry, I don't have reliable information about that. Please contact the PCDS office at support@pcds.edu.ph for accurate details."
        
        # If all checks pass, return the response
        return response

    def _generate_fallback_response(self, prompt: str, context: str) -> str:
        """Generate a basic response from context when Ollama is unavailable - ONLY for known topics"""
        prompt_lower = prompt.lower()
        
        # Fee-related questions
        if any(word in prompt_lower for word in ['fee', 'tuition', 'cost', 'payment', 'price', 'registration']):
            return """Thank you for your question about fees. Here are the standard registration fees at PCDS:

**High School (JHS/SHS)**
- Regular Program: PHP 1,700
- MWSP (Middle Weak/Strong Program): 
  - JHS: PHP 1,350
  - SHS: PHP 600

**College Program**
- Regular Program: PHP 1,500

Please note these are registration fees. For more detailed information about other charges and payment terms, please contact our Finance Office or visit the main office."""
        
        # Admission questions
        elif any(word in prompt_lower for word in ['admission', 'enroll', 'apply', 'requirements', 'documents needed']):
            return """Thank you for your interest in PCDS! Here are the admission requirements:

**For High School (JHS/SHS) Applicants:**
- Form 138 (Report Card)
- Birth Certificate
- Passport-size pictures (4x6)

**For College Applicants:**
- High School Card or Diploma
- Good Moral Certificate
- Birth Certificate
- Passport-size pictures

Please visit the Admissions Office for any additional requirements or clarification. You can also call us for more information."""
        
        # General welcome
        elif any(word in prompt_lower for word in ['hello', 'hi', 'help', 'what can you', 'thanks']):
            return """Welcome to PCDS Chatbot! I'm here to help you with information about:

- **Fees & Payments** - Registration and tuition information
- **Admissions** - How to apply and requirements
- **School Programs** - JHS, SHS, and College courses
- **Contact Information** - How to reach us

Feel free to ask me anything about PCDS!"""
        
        # If there's relevant context from documents, use it
        elif context and len(context) > 50:
            return f"""I found some relevant information:

{context}

If you need more specific information, please contact our support team at support@pcds.edu.ph or visit our main office."""
        
        # Unknown or uncertain topics - refuse to answer
        else:
            return """I'm sorry, I don't have information about that. I'm specifically trained to help with PCDS-related questions such as:
- Registration fees and payments
- Admission requirements
- School programs and courses

For other questions, please contact the PCDS office at support@pcds.edu.ph or call our main office directly."""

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
        # PCDS enrollment and admission information
        self.documents = [
            {
                'title': 'High School Admission Requirements',
                'content': 'To enroll in PCDS High School (Junior High School and Senior High School), applicants need to submit: Form 138 (Report Card), Birth Certificate, and Passport-size pictures (4x6). No entrance examination is required for high school admission.',
                'keywords': ['admission', 'enroll', 'requirements', 'high school', 'jhs', 'shs', 'form 138', 'birth certificate', 'pictures']
            },
            {
                'title': 'College Admission Requirements',
                'content': 'To enroll in PCDS College programs, applicants need to submit: High School Card or Diploma, Good Moral Certificate, Birth Certificate, and Passport-size pictures. No entrance examination or GPA requirements are needed for college admission.',
                'keywords': ['admission', 'enroll', 'requirements', 'college', 'undergraduate', 'high school card', 'diploma', 'good moral', 'birth certificate']
            },
            {
                'title': 'Registration Fees',
                'content': 'PCDS Registration Fees: High School Regular Program PHP 1,700, MWSP JHS PHP 1,350, MWSP SHS PHP 600, College Regular Program PHP 1,500. These are one-time registration fees only.',
                'keywords': ['fees', 'registration', 'tuition', 'cost', 'payment', 'price', '1,700', '1,350', '600', '1,500']
            },
            {
                'title': 'Academic Programs',
                'content': 'PCDS offers the following programs: Junior High School (JHS), Senior High School (SHS), and College programs including Bachelor of Science in Information Technology (BSIT), Bachelor of Science in Nursing (BSN), Bachelor of Science in Radiologic Technology (BSRT), Bachelor of Science in Criminology (BS Criminology), Bachelor of Science in Hospitality Management (BSHM), and Diploma in Hotel and Restaurant Technology (DHRT).',
                'keywords': ['programs', 'courses', 'degrees', 'academics', 'bsit', 'bsn', 'bsrt', 'criminology', 'bshm', 'dhrt', 'jhs', 'shs']
            },
            {
                'title': 'Contact Information',
                'content': 'Contact PCDS at: Email: info@pcds.edu.ph, Phone: +63 2 123-4567, Website: www.pcds.edu.ph. Visit our main campus in Davao City.',
                'keywords': ['contact', 'email', 'phone', 'website', 'address', 'location']
            }
        ]

    def retrieve_relevant_context(self, query: str, max_docs: int = 3) -> str:
        """
        Retrieve relevant documents based on keyword matching
        This is a simple implementation - for production, use embeddings and vector search
        """
        import re
        query_lower = query.lower()
        query_words = set(re.findall(r"\b[a-z0-9]+\b", query_lower))
        relevant_docs = []

        for doc in self.documents:
            # Simple keyword matching with punctuation normalization
            doc_keywords = set(doc['keywords'])
            if query_words & doc_keywords or any(keyword in query_lower for keyword in doc_keywords):
                relevant_docs.append(doc)

        # Limit number of documents
        relevant_docs = relevant_docs[:max_docs]

        # Combine into context
        context_parts = []
        for doc in relevant_docs:
            context_parts.append(f"From {doc['title']}: {doc['content']}")

        return "\n\n".join(context_parts)