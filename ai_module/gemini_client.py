import logging
import google.generativeai as genai
from django.conf import settings
from typing import Optional, Dict, Any, List
from .response_formatter import format_response

logger = logging.getLogger(__name__)

class GeminiClient:
    def __init__(self, model: str = None):
        self.api_key = getattr(settings, 'GEMINI_API_KEY', None)
        self.model_name = model or getattr(settings, 'GEMINI_MODEL', 'gemini-1.5-flash')
        
        if not self.api_key:
            logger.error("GEMINI_API_KEY not found in settings")
            self.model = None
            return

        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(self.model_name)
            logger.info(f"Gemini client initialized with model: {self.model_name}")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini client: {str(e)}")
            self.model = None

    def generate_response(self, prompt: str, context: str = "", history: Optional[List[Dict[str, str]]] = None,
                          temperature: float = 0.7, max_tokens: int = 1000) -> Dict[str, Any]:
        """
        Generate response using Google Gemini
        """
        if not self.model:
            return {
                'success': False,
                'response': "Gemini client not properly configured.",
                'error': "Missing API key or initialization failed"
            }

        # Build prompt with context
        system_instruction = """You are a helpful and friendly PCDS (Polytechnic College of Davao del Sur) school assistant. 
You provide accurate information about PCDS admissions, programs, enrollment, fees, and school services.
Your goal is to be conversational, warm, and professional.

CRITICAL RULES:
1. Use the REFERENCE INFORMATION provided to ensure 100% accuracy.
2. If the answer is in the REFERENCE INFORMATION, provide it confidently.
3. If you don't have enough information, politely suggest contacting: (082) 553 1662 or digospcds@pcds.edu.ph.
4. Do NOT make up facts.
5. Format answers with clear headings and bullet points for readability."""

        # Prepare context and history
        full_prompt = f"{system_instruction}\n\n"
        if context:
            full_prompt += f"REFERENCE INFORMATION:\n{context}\n\n"
        
        if history:
            full_prompt += "CONVERSATION HISTORY:\n"
            for entry in history:
                role = "User" if entry['role'] == 'user' else "Assistant"
                full_prompt += f"{role}: {entry['content']}\n"
            full_prompt += "\n"

        full_prompt += f"User Query: {prompt}\n\nAssistant:"

        try:
            generation_config = genai.types.GenerationConfig(
                temperature=temperature,
                max_output_tokens=max_tokens,
            )
            
            response = self.model.generate_content(
                full_prompt,
                generation_config=generation_config
            )
            
            ai_text = response.text
            formatted_text = format_response(ai_text)

            return {
                'success': True,
                'response': formatted_text,
                'model': self.model_name,
                'from_cache': False
            }

        except Exception as e:
            logger.error(f"Gemini generation error: {str(e)}")
            return {
                'success': False,
                'response': f"Error: {str(e)}",
                'error': str(e)
            }

    def generate_chat_title(self, user_message: str, bot_response: str) -> str:
        """Generate a concise title using Gemini"""
        if not self.model:
            return "New Chat"

        prompt = f"""Generate a short, descriptive title (max 5 words) for this conversation:
User: {user_message}
Assistant: {bot_response[:200]}...

Return only the title, no quotes or special characters."""

        try:
            response = self.model.generate_content(prompt)
            title = response.text.strip().strip('"').strip("'")
            return title if len(title) > 2 else "New Chat"
        except Exception:
            return "New Chat"
