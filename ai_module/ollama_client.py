"""Light wrapper for calling an LLM service (e.g., Ollama)."""

import os
import glob
import requests
import json
import logging
from django.conf import settings
from typing import Optional, Dict, Any
import time
from .response_formatter import format_response

logger = logging.getLogger(__name__)

class OllamaClient:
    def __init__(self, base_url: str = None, model: str = None, use_rag: bool = False):
        self.base_url = base_url or settings.OLLAMA_BASE_URL
        self.model = model or settings.OLLAMA_MODEL
        self.timeout = getattr(settings, 'OLLAMA_TIMEOUT', 120)  # Reset to 120s for heavier models
        self.max_retries = 2 # Reduced retries to fail faster if blocked
        self.retry_delay = 2  # Increased delay for recovery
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

        stats = self.rag_system.get_stats()
        if stats.get('has_documents'):
            logger.info(f"RAG already populated with {stats.get('total_chunks')} document chunks")
            return

        try:
            # Load sample PCDS documents first
            from .sample_documents import load_pcds_documents

            count = load_pcds_documents(self.rag_system)
            logger.info(f"Loaded {count} sample PCDS documents into RAG system")

        except Exception as e:
            logger.error(f"Error loading sample documents into RAG system: {str(e)}")
            import traceback
            logger.error(f"RAG population traceback: {traceback.format_exc()}")

        # In case PDF uploads exist, load them as well
        try:
            self._load_pdf_documents()
        except Exception as e:
            logger.warning(f"PDF document loading skipped or failed: {e}")

        stats = self.rag_system.get_stats()
        logger.info(f"RAG system now has {stats.get('total_chunks', 0)} documents")

    def _load_pdf_documents(self):
        """Load PDFs from the local pdf_documents directory into the RAG system"""
        base_dir = getattr(settings, 'BASE_DIR', os.getcwd())
        pdf_dir = os.path.join(base_dir, 'pdf_documents')
        if not os.path.isdir(pdf_dir):
            logger.info(f"PDF directory not found: {pdf_dir}")
            return

        pdf_files = glob.glob(os.path.join(pdf_dir, '*.pdf'))
        if not pdf_files:
            logger.info(f"No PDF files found in {pdf_dir}")
            return

        try:
            from PyPDF2 import PdfReader
        except ImportError:
            logger.warning("PyPDF2 is not installed; cannot load PDF documents")
            return

        for pdf_file in pdf_files:
            try:
                reader = PdfReader(pdf_file)
                text = []
                for page in reader.pages:
                    page_text = page.extract_text() or ''
                    text.append(page_text)
                text_content = '\n'.join(text).strip()
                if not text_content:
                    logger.warning(f"No text extracted from PDF: {pdf_file}")
                    continue

                chunks = self._chunk_text(text_content, chunk_size=1000)
                documents = []
                filename = os.path.basename(pdf_file)
                for index, chunk in enumerate(chunks):
                    documents.append({
                        'content': chunk,
                        'metadata': {
                            'source': filename,
                            'category': 'pdf',
                            'chunk_index': index,
                            'total_chunks': len(chunks),
                            'file_type': 'pdf'
                        }
                    })

                self.rag_system.add_documents_batch(documents)
                logger.info(f"Added {len(documents)} chunks from PDF: {filename}")
            except Exception as e:
                logger.error(f"Failed to load PDF {pdf_file}: {e}")

    def _chunk_text(self, text: str, chunk_size: int = 1000):
        """Split text into chunks of approximately chunk_size characters"""
        words = text.split()
        chunks = []
        current_chunk = []
        current_length = 0

        for word in words:
            if current_length + len(word) + 1 <= chunk_size:
                current_chunk.append(word)
                current_length += len(word) + 1
            else:
                chunks.append(' '.join(current_chunk))
                current_chunk = [word]
                current_length = len(word) + 1

        if current_chunk:
            chunks.append(' '.join(current_chunk))

        return chunks

    def check_connection(self) -> bool:
        """Check if Ollama is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False

    def generate_response(self, prompt: str, context: str = "", history: Optional[list] = None,
                          temperature: float = 0.7, max_tokens: int = 500) -> Dict[str, Any]:
        """
        Generate response using Ollama with retry logic, RAG, and chat history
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
            except Exception as e:
                logger.error(f"RAG retrieval error: {e}")
                used_rag = False

        # Combine provided context with RAG context
        full_context = context
        if rag_context:
            if full_context:
                full_context += "\n\n" + rag_context
            else:
                full_context = rag_context

        prompt_lower = (prompt or "").lower()
        model_lower = (self.model or "").lower()

        # Tiny local models can hallucinate on pricing details.
        # For fee/tuition intents, return a deterministic approved answer.
        if "tinyllama" in model_lower and any(
            term in prompt_lower for term in ["tuition", "fee", "fees", "cost", "price", "payment"]
        ):
            safe_fee_response = format_response("""Here's the tuition fee guidance for PCDS:

Estimated Tuition Fee (College, per semester):
• PHP 20,000 to PHP 30,000+

Important Notes:
• This is an estimated range only.
• Actual fees vary by program, year level, and enrolled units.
• Additional charges may include registration, laboratory, and miscellaneous fees.

For an official and accurate assessment, please visit the Finance Department / Cashier's Office or call (082) 553 1662.""")

            return {
                'success': True,
                'response': safe_fee_response,
                'suggestions': [
                    "What are the admission requirements?",
                    "What programs does PCDS offer?",
                    "When is the enrollment schedule?"
                ],
                'model': f"{self.model}-guarded",
                'total_duration': 0,
                'from_cache': False,
                'used_rag': used_rag,
                'has_documents': has_documents,
                'document_count': document_count,
                'guardrail_mode': True
            }

        # Build conversation history string
        history_str = ""
        if history:
            history_str = "\n\nCONVERSATION HISTORY:\n"
            for entry in history:
                role = "User" if entry['role'] == 'user' else "Assistant"
                history_str += f"{role}: {entry['content']}\n"

        # Prepare the system prompt
        system_prompt = f"""You are a helpful and friendly PCDS (Polytechnic College of Davao del Sur) school assistant. You provide accurate information about PCDS admissions, programs, enrollment, fees, and school services.

Your goal is to be conversational, warm, and professional - like a helpful school staff member who genuinely cares about students.

PERSONALITY:
- Warm, empathetic, and encouraging.
- Professional but accessible.
- Intelligent and context-aware (you remember what was just discussed).

COMMUNICATION STYLE:
- Use natural greetings (e.g., "Hello!", "Good day!", "I'd be happy to help with that").
- Use smooth transitions between topics.
- If a user asks a follow-up, acknowledge the context (e.g., "As I mentioned earlier...", "Regarding the requirements we discussed...").
- Format answers with clear headings, bullet points, and ample white space for readability.
- If you are using {self.model}, leverage its specific strengths for reasoning and detail.

CRITICAL RULES:
1. Use the REFERENCE INFORMATION provided to ensure 100% accuracy. If the answer is in the REFERENCE INFORMATION, provide it confidently.
2. Use the CONVERSATION HISTORY to maintain a natural dialogue flow.
3. If you don't have enough information in the context, politely suggest contacting the relevant office: (082) 553 1662 or digospcds@pcds.edu.ph.
4. Do NOT make up facts. Accuracy is more important than being clever.
5. Provide a 'smart' response by synthesizing information from history and context.
6. Be confident when the information is provided in the REFERENCE INFORMATION. Avoid phrases like "I am not certain" or "I am not sure" if the answer is present in the context.

TUITION FEE INFORMATION:
- Estimated tuition fee per semester: PHP 20,000 to PHP 30,000+ for college programs
- This is an estimated range and may vary by program, year level, and units enrolled
- Actual fees are determined during enrollment assessment at the Cashier's Office
- Additional fees may include: registration fees, laboratory fees, miscellaneous fees
- Payment options include: full payment, installment plans (subject to approval), scholarships, government financial assistance
- For accurate fee assessment, students should visit the Finance Department or Registrar's Office

When users ask about tuition fees (e.g., "how much tuition", "tuition fee", "cost of enrollment"), provide the estimated range of PHP 20,000 to PHP 30,000+ per semester and explain that actual fees vary. Always recommend visiting the Finance Department for an official assessment.

FOLLOW-UP SUGGESTIONS:
At the very end of your response, please provide 2-3 short, relevant follow-up questions the user might want to ask next.
Format them exactly like this:
[SUGGESTIONS]
1. Question 1?
2. Question 2?
3. Question 3?
[/SUGGESTIONS]"""

        # Format the final prompt for Ollama
        context_section = f"\n\nREFERENCE INFORMATION:\n{full_context}\n" if full_context else ""
        
        full_prompt = f"System: {system_prompt}{context_section}{history_str}\n\nUser: {prompt}\n\nAssistant:"

        # Prepare request payload with optimized settings for speed and token control.
        # Local models on lower-RAM machines benefit from smaller context windows
        # and output caps to avoid very long "thinking" times.
        if "tinyllama" in model_lower:
            local_num_ctx = 1024
            local_num_predict = min(max_tokens, 160)
            local_top_k = 20
            local_top_p = 0.8
        elif "llama3:8b" in model_lower:
            local_num_ctx = 2048
            local_num_predict = min(max_tokens, 240)
            local_top_k = 30
            local_top_p = 0.85
        else:
            local_num_ctx = 4096
            local_num_predict = max_tokens
            local_top_k = 30
            local_top_p = 0.85

        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": local_num_predict,
                "top_k": local_top_k,
                "top_p": local_top_p,
                "repeat_penalty": 1.1,
                "num_ctx": local_num_ctx,
                "stop": ["User:", "Assistant:", "System:"] # Prevent runaway generation
            }
        }

        # Attempt request with retries
        for attempt in range(self.max_retries):
            try:
                logger.info(f"Sending request to Ollama (attempt {attempt + 1}/{self.max_retries})")

                response = requests.post(
                    f"{self.base_url}/api/generate",
                    json=payload,
                    timeout=self.timeout
                )

                if response.status_code == 200:
                    result = response.json()
                    ai_response_text = result.get('response', '')
                    done_reason = result.get('done_reason')
                    logger.info(f"Ollama response received, done_reason: {done_reason}")
                    
                    # If generation stopped because of token cap, retry once with more room.
                    # Skip this retry for local models to keep latency predictable.
                    is_local_model = "tinyllama" in model_lower or "llama3:8b" in model_lower
                    if (not is_local_model) and done_reason == 'length' and payload["options"]["num_predict"] < 800:
                        logger.warning(
                            "Response hit token limit at %s tokens; retrying with a higher cap",
                            payload["options"]["num_predict"],
                        )
                        retry_payload = {
                            **payload,
                            "options": {
                                **payload["options"],
                                "num_predict": 800,
                            },
                        }
                        retry_response = requests.post(
                            f"{self.base_url}/api/generate",
                            json=retry_payload,
                            timeout=self.timeout
                        )
                        if retry_response.status_code == 200:
                            result = retry_response.json()
                            ai_response_text = result.get('response', ai_response_text)
                    
                    # Validate response to prevent hallucinations
                    validated_response = self._validate_response(ai_response_text, prompt, full_context)
                    
                    # Extract suggestions
                    suggestions = []
                    import re
                    suggestion_match = re.search(r'\[SUGGESTIONS\](.*?)\[/SUGGESTIONS\]', validated_response, re.DOTALL)
                    if suggestion_match:
                        suggestion_block = suggestion_match.group(1)
                        # Clean the main response by removing the suggestion block
                        validated_response = validated_response.replace(suggestion_match.group(0), '').strip()
                        # Parse questions
                        raw_suggestions = re.findall(r'\d+\.\s*(.*?)(?=\n|$)', suggestion_block)
                        suggestions = [s.strip() for s in raw_suggestions if s.strip()]

                    # Format response to remove asterisks and apply clean formatting
                    formatted_response = format_response(validated_response)
                    
                    return {
                        'success': True,
                        'response': formatted_response,
                        'suggestions': suggestions,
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
            'response': format_response(fallback_response),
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
            return format_response(response)
        
        # Check 2: If context was provided but response still says "I don't know", mark as failure
        # This suggests RAG context wasn't used properly
        if context and ("i don't have information" in response_lower or "i'm not sure" in response_lower):
            logger.warning("Response says uncertain despite available context - returning context-based response")
            # Extract key info from context and format it
            return format_response(f"Based on PCDS records:\n\n{context[:500]}")
        
        # Check 3: Detect hallucinated fees (making up different numbers)
        if any(word in prompt_lower for word in ['fee', 'tuition', 'cost', 'price']):
            has_correct_fee = any(fee in response for fee in correct_fees)
            # Check if response mentions PHP prices that aren't in our known list
            import re
            php_amounts = re.findall(r'PHP\s*[\d,]+', response)
            has_wrong_fee = False
            for amount in php_amounts:
                # Only flag as wrong if it's not one of our known fees AND it's a reasonable amount
                # Allow some flexibility for legitimate fee amounts that might not be in our exact list
                if not any(fee in amount for fee in correct_fees):
                    # Extract the numeric part to check if it's reasonable
                    num_amount = re.sub(r'[^\d]', '', amount)
                    if num_amount and int(num_amount) > 50000:  # Only flag very high amounts as potential hallucinations
                        has_wrong_fee = True
                        logger.warning(f"Detected potential hallucinated fee: {amount}")
            
            if not has_correct_fee and has_wrong_fee:
                logger.warning("Response contains potentially incorrect high fee information: %s", php_amounts)
                # Log but don't replace.
        
        # Check 4: Detect hallucinated admission documents
        if any(word in prompt_lower for word in ['admission', 'apply', 'requirement', 'document', 'enroll', 'enrollment']):
            has_known_docs = any(doc in response_lower for doc in correct_docs)
            
            # Check for hallucinated requirements that PCDS doesn't have
            hallucinated_terms = ['gpa', 'grade point average', 'entrance exam', 'entrance examination', 'interview', 'entrance test', 'exam results', 'test results']
            has_hallucinated_terms = any(term in response_lower for term in hallucinated_terms)
            
            if has_hallucinated_terms:
                logger.warning("Response contains potentially hallucinated admission requirements (GPA, exams, interviews)")
                # Don't replace, just log. Let the user see the AI's response.
            
            if not has_known_docs and len(response) > 100:
                # Response about requirements but no known docs mentioned
                logger.warning("Response about admission lacks known required documents")
                # Don't replace, just log.
        
        # Check 5: If response is too vague or evasive about PCDS-specific questions
        if ('i think' in response_lower or 'maybe' in response_lower or 'possibly' in response_lower) and any(word in prompt_lower for word in ['pcds', 'fee', 'admission', 'registration']):
            logger.warning("Response is uncertain about PCDS topic: %s", response[:100])
            # Don't replace.
        
        # If all checks pass, return the response
        return format_response(response)

    def _generate_fallback_response(self, prompt: str, context: str) -> str:
        """Generate a basic response from context when Ollama is unavailable"""
        prompt_lower = prompt.lower()
        
        # Class schedule/department questions - use context if available
        if any(word in prompt_lower for word in ['schedule', 'class', 'subject', 'department', 'year', 'semester', 'curriculum']):
            if context:
                logger.info("Using context for class schedule question")
                return format_response(f"Based on PCDS class schedules:\n\n{context[:600]}")
        
        # Fee-related questions
        if any(word in prompt_lower for word in ['fee', 'tuition', 'cost', 'payment', 'price', 'registration']):
            return format_response("""Here are the registration fees at PCDS:

High School Programs:
• Regular Program: PHP 1,700
• MWSP Junior High School: PHP 1,350
• MWSP Senior High School: PHP 600

College Programs:
• Regular Program: PHP 1,500

These are one-time registration fees. For detailed tuition fees and other charges, please contact the Finance Office at (082) 553 1662 or visit the campus for the most current information.""")
        
        # Admission questions
        elif any(word in prompt_lower for word in ['admission', 'enroll', 'apply', 'requirements', 'documents needed']):
            return format_response("""Thank you for your interest in PCDS! Here's everything you need to know about enrollment:

Admission Requirements:

For New Students:
• Form 138 (High School Report Card)
• Certificate of Good Moral Character
• 2 Recent Passport Size Photos
• Photocopy of PSA Birth Certificate
• Photocopy of Marriage Contract (for Married Female enrollees)
• Other requirements per MORPHE/CHED/TESDA

For Transferees:
• Certificate of Transfer (Honorable Dismissal)
• Transcript of Records
• Certificate of Good Moral Character
• 2 Recent Passport Size Photos
• Photocopy of PSA Birth Certificate
• Photocopy of Marriage Contract (for Married Female enrollees)

Enrollment Procedure (8 Steps):

1. Approach Registrar Office to get Pre-enrollment Form and fill it up
2. Look for Program Head according to your program for validation and signature
3. Go to Registrar's Office to submit Pre-enrollment Form and get Enrollment Form (blue one), fill it up
4. Prepare entrance fee payment, approach Cashier's Priority Number attendant and get a Priority Number
5. When your priority number is called, approach the cashier and submit Enrollment Form with entrance fee payment
6. Wait for your family name to be called
7. After cashier gives receipt, assessment, and pre-enrollment form, approach Registrar's Office to submit pre-enrollment form for validation and get "enrolled" stamp
8. After getting the stamp, approach Enrollment Encoder Section to encode courses and finalize enrollment

Please visit the Admissions Office for any additional requirements or clarification. You can call us at (082) 553 1662 or email digospcds@pcds.edu.ph.""")
        
        # Programs questions
        elif any(word in prompt_lower for word in ['program', 'course', 'offer', 'major', 'degree']):
            return format_response("""PCDS offers the following programs:

Bachelor's Degree Programs:
• Bachelor of Science in Criminology
• Bachelor of Science in Hospitality Management
• Bachelor of Science in Information Technology
• Bachelor of Science in Nursing
• Bachelor of Science in Radiologic Technology

Diploma Program:
• Diploma in Hotel and Restaurant Technology

We also offer TESDA courses and basic education programs. For more details about specific programs, please visit our campus or contact us at (082) 553 1662.""")
        
        # General welcome
        elif any(word in prompt_lower for word in ['hello', 'hi', 'help', 'what can you', 'thanks', 'greetings']):
            return format_response("""Hello! Welcome to PCDS Chatbot! I'm here to help you with information about:

• Admissions - Requirements and procedures
• Programs - Courses and degrees we offer
• Enrollment - Process and schedules
• Contact - How to reach us
• General school information

Feel free to ask me anything about PCDS! I'm happy to assist you.""")
        
        # If there's relevant context from documents, use it
        elif context and len(context) > 50:
            return format_response(f"""I found some relevant information:

{context}

If you need more specific information, please contact our support team at digospcds@pcds.edu.ph or call (082) 553 1662.""")
        
        # Unknown or uncertain topics - refuse to answer
        else:
            return format_response("""I'm sorry, I don't have complete information about that. I'm specifically trained to help with PCDS-related questions such as admissions, programs, enrollment, and general school information.

For other questions, please contact the PCDS office at (082) 553 1662 or email digospcds@pcds.edu.ph. Our staff will be happy to assist you!""")

    def generate_chat_title(self, user_message: str, bot_response: str) -> str:
        """Generate a concise chat title based on the first user message and bot response"""
        title_prompt = f"""Generate a short, descriptive title (max 5 words) for this conversation:

User: {user_message}
Assistant: {bot_response[:200]}...

Rules:
- Maximum 5 words
- Capture the main topic/question
- Use title case (first letter capitalized)
- Be specific and helpful
- No quotes or special characters
- Examples: "Admission Requirements", "Tuition Fee Inquiry", "Course Schedule Questions"

Title:"""

        payload = {
            "model": self.model,
            "prompt": title_prompt,
            "stream": False,
            "options": {
                "temperature": 0.3,
                "num_predict": 20,
                "top_k": 10,
                "top_p": 0.9
            }
        }

        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=10  # Shorter timeout for titles
            )

            if response.status_code == 200:
                result = response.json()
                title = result.get('response', '').strip()
                
                # Clean up the title
                title = title.strip(' "').strip('"').strip("'")
                title = title.replace('\n', ' ').replace('\r', '')
                
                # Ensure it's not too long
                if len(title) > 50:
                    title = ' '.join(title.split()[:5])
                
                # Fallback if title generation failed
                if not title or len(title) < 3:
                    words = user_message.split()
                    if words:
                        return ' '.join(words[:5]).title()
                    return "New Chat"
                
                return title
            else:
                logger.warning(f"Title generation failed: {response.status_code}")
                # Fallback to user message snippet if LLM fails
                words = user_message.split()
                if words:
                    fallback_title = ' '.join(words[:5])
                    if len(fallback_title) > 47:
                        fallback_title = fallback_title[:47] + "..."
                    return fallback_title.title()
                return "New Chat"

        except Exception as e:
            logger.error(f"Error generating chat title: {str(e)}")
            # Fallback to user message snippet
            words = user_message.split()
            if words:
                fallback_title = ' '.join(words[:5])
                if len(fallback_title) > 47:
                    fallback_title = fallback_title[:47] + "..."
                return fallback_title.title()
            return "New Chat"

    def generate_follow_up_questions(self, user_message: str, bot_response: str, limit: int = 3) -> list:
        """Generate follow-up questions based on the conversation"""
        followup_prompt = f"""Based on this conversation, generate {limit} relevant follow-up questions a user might ask:

User: {user_message}
Assistant: {bot_response[:300]}...

Rules:
- Generate exactly {limit} follow-up questions
- Questions should be natural and helpful
- Questions should be related to PCDS (school, admissions, programs, etc.)
- Each question should be on a separate line
- No numbering, just the questions
- Keep questions concise (under 15 words each)

Follow-up questions:"""

        payload = {
            "model": self.model,
            "prompt": followup_prompt,
            "stream": False,
            "options": {
                "temperature": 0.5,
                "num_predict": 50,  # Reduced for faster generation
                "top_k": 20,
                "top_p": 0.8
            }
        }

        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=10  # Shorter timeout for follow-ups
            )

            if response.status_code == 200:
                result = response.json()
                questions_text = result.get('response', '').strip()
                
                # Parse questions from response
                questions = [q.strip() for q in questions_text.split('\n') if q.strip() and len(q.strip()) > 3]
                return questions[:limit]
            else:
                logger.warning(f"Follow-up generation failed: {response.status_code}")
                return []

        except requests.exceptions.Timeout:
            logger.warning("Follow-up question generation timed out")
            return []
        except Exception as e:
            logger.error(f"Error generating follow-up questions: {str(e)}")
            return []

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
        self.documents = []

        # Load the full sample document set if available
        try:
            from ai_module.sample_documents import PCDS_DOCUMENTS

            for doc in PCDS_DOCUMENTS:
                metadata = doc.get('metadata', {})
                self.documents.append({
                    'title': metadata.get('title', 'PCDS Document'),
                    'content': doc.get('content', ''),
                    'source': metadata.get('department', 'All'),
                    'category': metadata.get('category', 'General'),
                    'department': str(metadata.get('department', 'All')).lower()
                })
        except Exception as e:
            logger.warning(f"Could not load sample documents for fallback retriever: {e}")

        # Add static fallback docs for admissions, fees, and contact info
        self.documents.extend([
            {
                'title': 'High School Admission Requirements',
                'content': 'To enroll in PCDS High School (Junior High School and Senior High School), applicants need to submit: Form 138 (Report Card), Birth Certificate, and Passport-size pictures (4x6). No entrance examination is required for high school admission.',
                'source': 'Static',
                'category': 'Admissions',
                'department': 'all'
            },
            {
                'title': 'College Admission Requirements',
                'content': 'To enroll in PCDS College programs, applicants need to submit: High School Card or Diploma, Good Moral Certificate, Birth Certificate, and Passport-size pictures. No entrance examination or GPA requirements are needed for college admission.',
                'source': 'Static',
                'category': 'Admissions',
                'department': 'all'
            },
            {
                'title': 'Registration Fees',
                'content': 'PCDS Registration Fees: High School Regular Program PHP 1,700, MWSP JHS PHP 1,350, MWSP SHS PHP 600, College Regular Program PHP 1,500. These are one-time registration fees only.',
                'source': 'Static',
                'category': 'Finance',
                'department': 'all'
            },
            {
                'title': 'Academic Programs',
                'content': 'PCDS offers the following programs: Junior High School (JHS), Senior High School (SHS), and College programs including Bachelor of Science in Information Technology (BSIT), Bachelor of Science in Nursing (BSN), Bachelor of Science in Radiologic Technology (BSRT), Bachelor of Science in Criminology (BS Criminology), Bachelor of Science in Hospitality Management (BSHM), and Diploma in Hotel and Restaurant Technology (DHRT).',
                'source': 'Static',
                'category': 'Programs',
                'department': 'all'
            },
            {
                'title': 'Contact Information',
                'content': 'Contact PCDS at: Email: info@pcds.edu.ph, Phone: +63 2 123-4567, Website: www.pcds.edu.ph. Visit our main campus in Davao City.',
                'source': 'Static',
                'category': 'Contact',
                'department': 'all'
            }
        ])

        # Load uploaded PDF documents for fallback retrieval
        self._load_pdf_documents()

    def _load_pdf_documents(self):
        """Load PDFs from the local pdf_documents directory for fallback retrieval."""
        base_dir = getattr(settings, 'BASE_DIR', os.getcwd())
        pdf_dir = os.path.join(base_dir, 'pdf_documents')
        if not os.path.isdir(pdf_dir):
            logger.info(f"PDF directory not found for fallback retriever: {pdf_dir}")
            return

        pdf_files = glob.glob(os.path.join(pdf_dir, '*.pdf'))
        if not pdf_files:
            logger.info(f"No PDF files found for fallback retriever in {pdf_dir}")
            return

        try:
            from PyPDF2 import PdfReader
        except ImportError:
            logger.warning("PyPDF2 is not installed; cannot load PDF documents for fallback retriever")
            return

        for pdf_file in pdf_files:
            try:
                reader = PdfReader(pdf_file)
                text = []
                for page in reader.pages:
                    page_text = page.extract_text() or ''
                    text.append(page_text)
                text_content = '\n'.join(text).strip()
                if not text_content:
                    logger.warning(f"No text extracted from PDF: {pdf_file}")
                    continue

                for index, chunk in enumerate(self._chunk_text(text_content, chunk_size=1000)):
                    self.documents.append({
                        'title': f'PDF: {os.path.basename(pdf_file)} (chunk {index + 1})',
                        'content': chunk,
                        'source': os.path.basename(pdf_file),
                        'category': 'PDF',
                        'department': 'all'
                    })
            except Exception as e:
                logger.error(f"Failed to load PDF for fallback retriever {pdf_file}: {e}")

    def _chunk_text(self, text: str, chunk_size: int = 1000):
        words = text.split()
        chunks = []
        current_chunk = []
        current_length = 0

        for word in words:
            if current_length + len(word) + 1 <= chunk_size:
                current_chunk.append(word)
                current_length += len(word) + 1
            else:
                chunks.append(' '.join(current_chunk))
                current_chunk = [word]
                current_length = len(word) + 1

        if current_chunk:
            chunks.append(' '.join(current_chunk))

        return chunks

    def retrieve_relevant_context(self, query: str, max_docs: int = 5, require_pdf: bool = False) -> str:
        """
        Retrieve relevant documents based on keyword matching
        This is a simple implementation - for production, use embeddings and vector search
        """
        import re
        query_lower = query.lower()
        query_terms = [term for term in set(re.findall(r"\b[a-z0-9]+\b", query_lower))
                       if term not in {'what', 'are', 'the', 'is', 'in', 'of', 'for', 'and', 'to', 'a', 'an',
                                       'on', 'by', 'with', 'how', 'do', 'i', 'you', 'can', 'please', 'about',
                                       'this', 'that', 'these', 'your', 'our', 'it', 'its', 'subject', 'subjects',
                                       'pcds', 'school', 'campus', 'who', 'me', 'tell', 'know', 'give', 'show'}]
        is_schedule_query = any(
            keyword in query_lower
            for keyword in [
                'schedule', 'class', 'subject', 'subjects', 'section',
                'year 1', 'year 2', 'year 3', 'year 4', 'semester'
            ]
        )
        is_fee_query = any(
            keyword in query_lower
            for keyword in ['fee', 'tuition', 'cost', 'price', 'payment', 'registration', 'enrollment fee']
        )
        requested_department = None
        if re.search(r"\bit\b|information technology", query_lower):
            requested_department = "it"
        elif re.search(r"\bhm\b|hospitality", query_lower):
            requested_department = "hm"
        elif "nursing" in query_lower:
            requested_department = "nursing"
        elif "criminology" in query_lower or "crim" in query_lower:
            requested_department = "criminology"
        elif "radiologic" in query_lower or "radtech" in query_lower:
            requested_department = "radtech"

        scored_docs = []
        for doc in self.documents:
            source_value = str(doc.get('source', '')).lower()
            category_value = str(doc.get('category', '')).lower()
            title_value = str(doc.get('title', '')).lower()
            department_value = str(doc.get('department', 'all')).lower()
            if require_pdf and not source_value.endswith('.pdf'):
                continue

            content_lower = doc['content'].lower()
            score = 0

            for term in query_terms:
                if term.isdigit() and term in content_lower:
                    score += 3
                elif term in content_lower:
                    score += 1

            # Fee-related matching - prioritize finance/fee documents
            if is_fee_query and category_value == 'finance':
                score += 10
            if is_fee_query and 'fee' in title_value:
                score += 8
            if is_fee_query and any(word in content_lower for word in ['php', '1,700', '1,350', '600', '1,500']):
                score += 5

            if 'year 1' in query_lower and 'year 1' in content_lower:
                score += 4
            if 'year 2' in query_lower and 'year 2' in content_lower:
                score += 4
            if 'information technology' in query_lower and 'information technology' in content_lower:
                score += 5
            if 'radiologic technology' in query_lower and 'radiologic technology' in content_lower:
                score += 5
            if 'hospitality management' in query_lower and 'hospitality management' in content_lower:
                score += 5
            if 'criminology' in query_lower and 'criminology' in content_lower:
                score += 5
            if 'nursing' in query_lower and 'nursing' in content_lower:
                score += 5

            # For non-schedule questions, de-prioritize class schedule documents
            if not is_schedule_query and category_value == 'class schedules':
                score -= 3

            if is_schedule_query and requested_department:
                if department_value == requested_department:
                    score += 8
                else:
                    score -= 4

            if score > 0:
                scored_docs.append((score, doc))

        scored_docs.sort(key=lambda item: item[0], reverse=True)
        relevant_docs = [doc for _, doc in scored_docs[:max_docs]]

        # Combine into context
        context_parts = []
        for doc in relevant_docs:
            context_parts.append(f"From {doc['title']} ({doc.get('source', 'PCDS')}): {doc['content']}")

        return "\n\n".join(context_parts)