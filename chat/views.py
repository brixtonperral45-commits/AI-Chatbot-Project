import json
import logging
import re
import time
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.conf import settings
from django.utils import timezone

from .models import ChatSession, Message, Feedback, ConversationRating
from faq.utils import get_suggested_faqs
from ai_module.response_formatter import format_response
from ai_module.ollama_client import DocumentRetriever, OllamaClient
from ai_module.gemini_client import GeminiClient

logger = logging.getLogger(__name__)

# Shared lightweight retriever for fast context fallback
DOC_RETRIEVER = DocumentRetriever()
AVAILABLE_CHAT_MODELS = {
    "models/gemini-2.5-flash": {
        "label": "Gemini 2.5 Flash (Fastest)",
        "description": "Uses Google Gemini - lightning fast and high quality cloud model.",
    },
    "models/gemini-2.0-flash": {
        "label": "Gemini 2.0 Flash (Latest)",
        "description": "Uses Google Gemini 2.0 - the newest and fastest model.",
    },
    "tinyllama:latest": {
        "label": "Ultra Fast (Local)",
        "description": "Uses TinyLlama - very fast and uses minimal RAM (best for 8GB systems).",
    },
    "llama3:8b": {
        "label": "More Capable (Local)",
        "description": "Uses Llama 3 8B - smarter but requires more RAM.",
    },
}

def _generate_title_from_message(user_message: str, max_words: int = 5) -> str:
    """Create a stable title locally to avoid extra model calls."""
    if not user_message:
        return "New Chat"
    cleaned = re.sub(r"\s+", " ", user_message).strip()
    cleaned = re.sub(r"[^A-Za-z0-9\s]", "", cleaned)
    if not cleaned:
        return "New Chat"
    words = cleaned.split()
    return " ".join(words[:max_words]).title()


def _polite_closure_reply_plain() -> str:
    return (
        "You are welcome. If you have any other questions about PCDS admissions, programs, "
        "or enrollment, just ask."
    )


def _out_of_scope_reply_plain() -> str:
    return (
        "Sorry, I can only help with questions related to PCDS (Polytechnic College of Davao del Sur), "
        "such as admissions, programs, fees, enrollment, class schedules, and school services.\n\n"
        "If you have a school-related question, feel free to ask. For other matters, please contact "
        "the school office at (082) 553 1662 or digospcds@pcds.edu.ph."
    )


# Broad match for PCDS / school-adjacent topics (English + common local terms).
_PCDS_TOPIC_RE = re.compile(
    r"\b("
    r"pcds|polytechnic college of davao|davao del sur|digos|kiagot|"
    r"admission|admissions|enroll|enrollment|registration|registrar|"
    r"tuition|fee|fees|payment|installment|scholarship|financial aid|"
    r"program|programs|course|courses|degree|bachelor|diploma|major|"
    r"tesda|nc\s*ii|nc2|skills training|"
    r"jhs|shs|junior high|senior high|basic education|k-12|"
    r"grade\s*[0-9]|year\s*[1-4]|semester|trimester|"
    r"campus|school|student|faculty|department|dean|"
    r"schedule|class schedule|subject|subjects|curriculum|section|"
    r"handbook|policy|mwsp|"
    r"bsit|bsn|bshm|bsrt|criminology|nursing|hospitality|radiologic|information technology|"
    r"form\s*138|good moral|birth certificate|psa|transferee|transfer|honorable dismissal|"
    r"ched|morphe|cashier|finance|assessment|"
    r"library|cafeteria|canteen|uniform|orientation|"
    r"clinic|medical|nurse|health|counsel|guidance|"
    r"contact|phone|email|address|location|website|"
    r"exam|board|recognition|announcement|bulletin|"
    r"requirement|requirements|document|documents|deadline|opening|vacation|holiday|"
    r"apply|application|applicant"
    r")\b",
    re.I,
)

# User asking what the bot is / can do — still on-topic for this assistant.
_BOT_META_RE = re.compile(
    r"(^|\b)("
    r"what can you (do|help)|what do you do|who are you|your purpose|capabilities|"
    r"how does (this|the) (chat|bot) work|what is this (bot|chatbot)|"
    r"what (kind|sort) of questions"
    r")(\b|$)",
    re.I,
)

_POLITE_CLOSURE_RE = re.compile(
    r"^(thanks?|thank you|thx|ty|tysm|ok thanks|thanks a lot|much appreciated|"
    r"goodbye|bye|see you|that's all)\b[!.]*\s*$",
    re.I,
)

_SHORT_FOLLOWUP_RE = re.compile(
    r"^(yes|no|yeah|nope|yep|ok|okay|sure|please|go on|continue|"
    r"tell me more|what else|can you explain|elaborate|more details|"
    r"what about that|how about that|and then)\b[?.!]*\s*$",
    re.I,
)


def _last_assistant_text(history_list: list) -> str:
    for entry in reversed(history_list):
        if entry.get("role") == "assistant":
            return entry.get("content") or ""
    return ""


def _message_is_pcds_in_scope(user_message: str, history_list: list, has_uploaded_file: bool) -> bool:
    """Return True only if we should call retrieval / LLM (school-related or allowed follow-up)."""
    if has_uploaded_file:
        return True
    text = (user_message or "").strip()
    if not text:
        return False
    if _BOT_META_RE.search(text):
        return True
    if _PCDS_TOPIC_RE.search(text):
        return True
    # Short continuation after a substantive PCDS reply.
    if len(text) <= 55 and _SHORT_FOLLOWUP_RE.match(text.strip()):
        prev = _last_assistant_text(history_list)
        if prev and (
            "pcds" in prev.lower()
            or "polytechnic" in prev.lower()
            or len(prev) > 180
        ):
            return True
    return False


def _clean_chunk_text(text: str, max_chars: int = 420) -> str:
    """Normalize noisy PDF text into readable single-line snippets."""
    if not text:
        return ""
    cleaned = re.sub(r'\s+', ' ', text).strip()
    cleaned = cleaned.replace("Powered by : AIMS", "").strip()
    if len(cleaned) > max_chars:
        shortened = cleaned[:max_chars].rstrip()
        # Prefer ending on a complete sentence to avoid cliffhanger output.
        last_punct = max(shortened.rfind("."), shortened.rfind("!"), shortened.rfind("?"))
        if last_punct > int(max_chars * 0.5):
            cleaned = shortened[:last_punct + 1].strip()
        else:
            cleaned = shortened.rstrip(" ,;:-")
            if cleaned and cleaned[-1] not in ".!?":
                cleaned += "."
    return cleaned

def _extract_subjects_from_text(text: str, limit: int = 8) -> list[str]:
    """Extract likely course/subject names and codes from noisy schedule chunks."""
    if not text:
        return []

    normalized = re.sub(r'\s+', ' ', text).strip()
    # Match patterns like "... Macro Perspective of Tourism and Hospitality THC 1 ..."
    # and "... Physical Education (Wellness & Fitness) PE 1 ..."
    pattern = re.compile(
        r'([A-Z][A-Za-z0-9&()/,\-\s]{5,80}?)\s+([A-Z]{2,5}\s?\d{1,3})\b'
    )
    matches = pattern.findall(normalized)

    cleaned_subjects = []
    seen = set()
    noise_tokens = {
        "SEMESTRAL CLASS SCHEDULES", "SubCode Description", "Class Schedule",
        "Department", "Section", "Instructor", "Year Level", "Slot Link",
        "Polytechnic College of Davao del Sur", "Powered by", "Page"
    }
    for name, code in matches:
        subject_name = name.strip(" -,:")
        subject_code = code.strip()
        if len(subject_name) < 6:
            continue
        if any(token.lower() in subject_name.lower() for token in noise_tokens):
            continue
        if subject_name.isupper() and len(subject_name.split()) <= 2:
            # Skip likely labels/headings
            continue

        item = f"{subject_name} ({subject_code})"
        key = item.lower()
        if key not in seen:
            seen.add(key)
            cleaned_subjects.append(item)
        if len(cleaned_subjects) >= limit:
            break

    return cleaned_subjects

def _is_schedule_query(query: str) -> bool:
    if not query:
        return False
    q = query.lower()
    return any(
        keyword in q
        for keyword in [
            "schedule", "class", "subject", "subjects", "section",
            "year 1", "year 2", "year 3", "year 4", "semester"
        ]
    )


def _extract_year_subjects(all_text: str, year: int, limit: int = 12) -> list[str]:
    """Extract bullet subjects from a specific YEAR section in schedule-like text."""
    if not all_text:
        return []
    pattern = re.compile(
        rf"YEAR\s+{year}\s*-\s*FIRST\s+SEMESTER:(.*?)(?:YEAR\s+[1-4]\s*-\s*FIRST\s+SEMESTER:|$)",
        flags=re.IGNORECASE | re.DOTALL,
    )
    match = pattern.search(all_text)
    if not match:
        return []
    section = match.group(1)
    subjects = []
    for line in section.splitlines():
        line = line.strip()
        if line.startswith("- "):
            candidate = line[2:].strip()
            if not candidate:
                continue
            lower = candidate.lower()
            if lower.startswith("sections:") or lower.startswith("classroom:") or lower.startswith("instructors:"):
                continue
            subjects.append(candidate)
        if len(subjects) >= limit:
            break
    return subjects


def _build_intent_response(user_query: str) -> str:
    """Return cleaner intent-based wording for common school questions."""
    q = (user_query or "").lower()
    has_word = lambda word: re.search(rf"\b{re.escape(word)}\b", q) is not None

    if any(k in q for k in ["core values", "spirit"]):
        return (
            "Core Values\n"
            "At Polytechnic College of Davao del Sur, Inc. the six core values that best define our school community are Service, Patriotism, Integrity, Respect, Innovation, and Transcendence (SPIRIT).\n\n"
            "Service. The school promotes a culture of generous service where work and studies are geared towards helping others and the community. The teachers impart knowledge and give themselves unselfishly. The students are developed and trained to become productive individuals with utmost professionalism and willingness to cooperate and work for the common good. Employees and administrators serve with the knowledge that service to others is their reason for being, and the school, as a whole give back to the society.\n"
            "Patriotism. The school believes that all members of its community should have a great love for our country and have a strong sense of national pride as Filipinos. In all school activities, Filipino culture is promoted and positive Filipino values are emphasized to inculcate a sense of nationalism. as such the students, teachers and employees become proud of their rich cultural heritage and have a fulfilling sense of identity as Filipinos amidst the challenges in the global setting.\n"
            "Integrity. The school advocates for all individuals to become morally upright persons and possessing exemplary values and conviction to serve as models for everyone. All members of the school community must adhere to the established code of conduct which serve as a guide for the people in all their dealings with the school and outside it . We must show honesty, good character, moral strength and cinsistency in personal, professional, academic, social and sport matter.\n"
            "Respect. The school respect which must be present in all members of the school community. At all times, utmost tolerance and respect for cultural, environmental, religious and social diversity, is practiced. Teachers, students, employees and administrators must show respect to each other and their lawful rights, to the school, the community as well as the environment. Bullying, littering, ostracism, discrimination and all form of disrespectful behaviour are discouraged and disciplined accordingly.\n"
            "Innovation. The school fosters a culture of creativity and forward-thinking by encouraging new ideas, critical thinking, and adaptability. Faculty members are empowered to use innovative teaching methods and modern technologies, while students are challenged to become resourceful, curious, and solution-oriented. Through research, collaboration, and openness to change, the school equips its community to thrive and lead in a rapidly evolving world.\n"
            "Transcendence. The school promotes the pursuit of excellence and the continuous journey of self-improvement. Transcendence means going beyond one's limitations and striving to reach one's fullest potential-academically, morally, and spiritually. Members of the school community are encouraged to rise above challenges with resilience, uphold noble ideals, and live with purpose. With a strong sense of mission, the school aspires to develop individuals who contribute meaningfully to society and humanity."
        )

    if any(k in q for k in ["president and ceo", "president & ceo", "who is the president", "pcds president", "sino president", "president ng pcds"]):
        return "The President and CEO of PCDS is **Dr. Jose J. Adlawan**."

    if any(k in q for k in ["vp for academic affairs", "vice president for academic affairs", "vpaa"]):
        return "The Vice President for Academic Affairs of PCDS is **Lilia G. Gabor, RN**."

    if "registrar" in q:
        return "The Registrar of PCDS is **Princess Hazel L. Fagaragan**."

    if any(k in q for k in ["chairperson", "board chair"]):
        return "The Chairperson of PCDS is **Dr. Marina L. Ledesma, RN, MAN**."

    if any(k in q for k in ["executive vice president", "evp", "coo"]):
        return "The Executive Vice President and COO of PCDS is **Marjufe Ramos-Tan, RN**."

    if any(k in q for k in ["late enrollment", "enroll late", "late enrolment", "late enroll", "pwede pa ba late enroll"]):
        return (
            "Yes, late enrollment is allowed at PCDS **within the late enrollment period**, but a late enrollment fee is charged. "
            "Once the late enrollment schedule has passed, enrollment is no longer accepted."
        )

    if has_word("vision") or has_word("mission") or has_word("goals") or has_word("vmg"):
        return (
            "Here is a concise PCDS VMG overview:\n"
            "- **Vision**: A leading educational institution in Southern Philippines maximizing human potentials.\n"
            "- **Mission**: Educational excellence through research, instruction, and community extension responsive to global trends.\n"
            "- **Goals**: Develop globally competent graduates, strengthen research, improve learning environment, build stakeholder partnerships, and uphold moral values."
        )

    if "transferee" in q and ("requirement" in q or "req" in q):
        return (
            "For **transferees**, common requirements include:\n"
            "- Certificate of Transfer (Honorable Dismissal)\n"
            "- Transcript of Records\n"
            "- Certificate of Good Moral Character\n"
            "- 2 recent passport size photos\n"
            "- Photocopy of PSA Birth Certificate\n"
            "- Photocopy of Marriage Contract (for married female enrollees)\n"
            "- Other requirements as may be provided by MORPHE, CHED, and TESDA"
        )

    if (
        "admission requirement" in q
        or "requirements for new" in q
        or "new student requirements" in q
        or "requirements for transferees" in q
        or "transferee requirements" in q
    ):
        return (
            "For **new students**, common requirements include Form 138, Good Moral Certificate, passport photos, and PSA Birth Certificate.\n"
            "For **transferees**, common requirements include transfer credential (Honorable Dismissal), Transcript of Records, Good Moral Certificate, photos, and PSA Birth Certificate.\n"
            "Additional requirements may apply based on CHED/TESDA/MORPHE guidelines."
        )

    if any(k in q for k in ["admission procedure", "how do i enroll", "enrollment process"]):
        return (
            "PCDS enrollment is generally: get pre-enrollment form from Registrar, have Program Head validation, submit and get enrollment form, pay cashier, return for enrolled stamp, then proceed to encoder for finalization."
        )

    if any(k in q for k in ["history", "founded", "founding", "when was pcds founded"]):
        return (
            "PCDS was registered with the SEC on **September 23, 1986** (originally as PSDS) and began operations in **SY 1987-1988**. "
            "It expanded programs over the years and later developed its current campus in Brgy. Kiagot, Digos City."
        )

    if any(k in q for k in ["programs", "courses offered", "what courses"]):
        return (
            "PCDS offers major programs including BS Criminology, BS Hospitality Management, BS Information Technology, BS Nursing, BS Radiologic Technology, and Diploma in Hotel and Restaurant Technology, "
            "plus basic education and TESDA/skills programs."
        )

    if "tesda" in q:
        return (
            "PCDS TESDA/skills offerings include Housekeeping NC II, Bartending NC II, F and B Servicing NC II, Front Office NC II, "
            "SMAW NC II, and Automotive Servicing NC II."
        )

    if "latest update" in q or "latest updates" in q or "bulletin" in q:
        return (
            "Recent website update topics include: Psychiatric Nursing (May 24, 2024), Nursing's Mock Board Examination (May 19, 2024), "
            "3rd Recognition Day (May 9, 2024), and CHED 30th Anniversary (May 9, 2024)."
        )

    if any(k in q for k in ["contact", "phone", "email", "how can i contact"]):
        return "You can contact PCDS via **(082) 553 1662** or **digospcds@pcds.edu.ph**."

    if "dean of engineering" in q or ("engineering" in q and "dean" in q):
        return "I'm sorry, I don't have information about a Dean of Engineering in the current PCDS knowledge base."

    if "tuition fee per subject" in q or ("per subject" in q and ("tuition" in q or "fee" in q)):
        return "I'm sorry, I don't have official per-subject tuition details in the current PCDS knowledge base. Please contact the Finance Office or Registrar for exact fees."

    return ""


def _format_pdf_retrieval_response(retrieved_context: str, user_query: str = "") -> str:
    """
    Convert raw retriever output into a clean, user-friendly message.
    Expected raw block format:
    From <title> (<source>): <content>
    """
    if not retrieved_context:
        return "No matching information was found in the school knowledge base."

    blocks = [block.strip() for block in retrieved_context.split("\n\n") if block.strip()]
    formatted_parts = []
    combined_content = []

    for block in blocks:
        match = re.match(r'^From\s+(.+?)\s+\((.+?)\):\s*(.*)$', block, flags=re.DOTALL)
        if match:
            combined_content.append(match.group(3))
        else:
            combined_content.append(block)

    intent_response = _build_intent_response(user_query)
    if intent_response:
        return intent_response

    if _is_schedule_query(user_query):
        formatted_parts.append("Here is what I found in the school records:")
    else:
        formatted_parts.append("Based on the available PCDS information:")

    all_text = " ".join(combined_content)

    # Keep subject extraction only for schedule/class queries.
    if _is_schedule_query(user_query):
        requested_year_match = re.search(r"\byear\s*([1-4])\b", user_query.lower())
        requested_year = int(requested_year_match.group(1)) if requested_year_match else None
        if requested_year:
            year_subjects = _extract_year_subjects(all_text, requested_year, limit=12)
            if year_subjects:
                formatted_parts.append("")
                formatted_parts.append(f"Year {requested_year} subjects found:")
                formatted_parts.extend([f"- {subject}" for subject in year_subjects])
                formatted_parts.append(
                    "\nYou can ask a follow-up like 'show schedule with day/time' or 'show section A only'."
                )
                return "\n".join(formatted_parts)

        subjects = _extract_subjects_from_text(all_text, limit=8)
        if subjects:
            formatted_parts.append("")
            formatted_parts.append("Relevant subjects or entries:")
            formatted_parts.extend([f"- {subject}" for subject in subjects])
        else:
            cleaned_preview = _clean_chunk_text(all_text, max_chars=500)
            if cleaned_preview:
                formatted_parts.append("")
                formatted_parts.append(cleaned_preview)
    else:
        cleaned_preview = _clean_chunk_text(all_text, max_chars=700)
        if cleaned_preview:
            formatted_parts.append("")
            formatted_parts.append(cleaned_preview)

    if _is_schedule_query(user_query):
        formatted_parts.append(
            "\nYou can ask a follow-up like 'HM section A only' or 'show Year 1 subjects only'."
        )
    return "\n".join(formatted_parts)


@require_http_methods(["GET"])
def chat_home(request):
    """Main chat interface"""
    import uuid
    # Get or create active session
    if request.user.is_authenticated:
        active_sessions = ChatSession.objects.filter(user=request.user, status='active').order_by('-last_activity')
        session = active_sessions.first()
        if not session:
            session = ChatSession.objects.create(
                user=request.user,
                title='New Chat',  # Explicitly set default title
                status='active',
                session_id=f'session_{uuid.uuid4().hex[:12]}'
            )
        elif active_sessions.count() > 1:
            # Keep the most recent active session and end duplicates
            for duplicate_session in active_sessions[1:]:
                duplicate_session.end_session()
    else:
        # For demo purposes, get or create a temporary session without user
        # Find the most recent active demo session
        session = ChatSession.objects.filter(user=None, status='active').order_by('-last_activity').first()
        if not session:
            session = ChatSession.objects.create(
                user=None,  # Allow null user for demo
                title='New Chat',  # Explicitly set default title
                status='active',
                session_id=f'demo_{uuid.uuid4().hex[:12]}'
            )

    # Get the latest messages for this session, then restore chronological order
    messages_list = list(session.messages.order_by('-timestamp')[:50])
    messages_list.reverse()

    logger.info(f"Chat home - User: {request.user}, Authenticated: {request.user.is_authenticated}, Session: {session.id}, Messages: {len(messages_list)}")

    # Get recent chat sessions for sidebar (only for authenticated users)
    chat_sessions = []
    if request.user.is_authenticated:
        chat_sessions = ChatSession.objects.filter(user=request.user).order_by('-last_activity')[:10]

    # Get suggested FAQs
    suggested_faqs = get_suggested_faqs("", limit=5)  # Empty query for general suggestions

    context = {
        'session': session,
        'current_session': session,
        'messages_list': messages_list,
        'chat_sessions': chat_sessions,
        'suggested_faqs': suggested_faqs,
        'available_models': AVAILABLE_CHAT_MODELS,
        'default_model': "models/gemini-2.5-flash",
        'title': 'PCDS Chatbot'
    }

    return render(request, 'chat/chat_home.html', context)


@login_required
@require_http_methods(["GET"])
def chat_history(request):
    """Display user's chat history"""
    sessions = ChatSession.objects.filter(user=request.user).order_by('-started_at')

    # Pagination
    paginator = Paginator(sessions, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'title': 'Chat History - PCDS Chatbot'
    }

    return render(request, 'chat/chat_history.html', context)


@login_required
@require_http_methods(["GET"])
def chat_session_detail(request, session_id):
    """View a specific chat session"""
    session = get_object_or_404(ChatSession, id=session_id, user=request.user)
    messages_list = session.messages.order_by('timestamp')

    # Get session statistics
    total_messages = messages_list.count()
    user_messages = messages_list.filter(sender='user').count()
    bot_messages = messages_list.filter(sender='bot').count()

    # Get feedback for this session
    feedback_list = Feedback.objects.filter(message__session=session).select_related('message')

    recent_sessions = ChatSession.objects.filter(user=request.user).order_by('-last_activity')[:10]

    context = {
        'session': session,
        'current_session': session,
        'recent_sessions': recent_sessions,
        'messages': messages_list,
        'messages_list': messages_list,
        'total_messages': total_messages,
        'user_messages': user_messages,
        'bot_messages': bot_messages,
        'feedback_list': feedback_list,
        'title': f'Chat Session - {session.started_at.strftime("%Y-%m-%d %H:%M")}'
    }

    return render(request, 'chat/chat_session_detail.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def send_message(request):
    """Handle sending a message and getting response"""
    try:
        if request.content_type == 'application/json':
            data = json.loads(request.body)
            user_message = data.get('message', '').strip()
            session_id = data.get('session_id')
            model_name = data.get('model', settings.OLLAMA_MODEL)
        else:
            user_message = request.POST.get('message', '').strip()
            session_id = request.POST.get('session_id')
            model_name = request.POST.get('model', settings.OLLAMA_MODEL)

        uploaded_file = request.FILES.get('file')

        if model_name not in AVAILABLE_CHAT_MODELS:
            model_name = settings.OLLAMA_MODEL

        if not user_message and not uploaded_file:
            return JsonResponse({'error': 'Empty message'}, status=400)

        start_time = time.time()

        # Get or create session
        if session_id:
            if request.user.is_authenticated:
                session = get_object_or_404(ChatSession, id=session_id, user=request.user)
            else:
                session = get_object_or_404(ChatSession, id=session_id, user=None)
        else:
            import uuid
            if request.user.is_authenticated:
                active_sessions = ChatSession.objects.filter(user=request.user, status='active').order_by('-last_activity')
                session = active_sessions.first()
                if not session:
                    session = ChatSession.objects.create(
                        user=request.user,
                        title='New Chat',
                        status='active',
                        session_id=f'session_{uuid.uuid4().hex[:12]}'
                    )
            else:
                session = ChatSession.objects.filter(user=None, status='active').order_by('-last_activity').first()
                if not session:
                    session = ChatSession.objects.create(
                        user=None,
                        title='New Chat',
                        status='active',
                        session_id=f'demo_{uuid.uuid4().hex[:12]}'
                    )

        session.update_activity()

        # Handle file upload and text extraction
        file_context = ""
        user_msg_params = {
            'session': session,
            'sender': 'user',
            'content': user_message or (f"Uploaded file: {uploaded_file.name}" if uploaded_file else ""),
        }
        
        if uploaded_file:
            user_msg_params['file'] = uploaded_file
            user_msg_params['file_name'] = uploaded_file.name
            user_msg_params['file_type'] = uploaded_file.content_type
            
            # Simple text extraction for text files, can expand later for PDFs
            if uploaded_file.content_type == 'text/plain':
                file_context = f"\n\nUPLOADED FILE CONTENT ({uploaded_file.name}):\n{uploaded_file.read().decode('utf-8')}"
            elif 'pdf' in uploaded_file.content_type:
                # Placeholder for PDF extraction
                file_context = f"\n\n[The user uploaded a PDF file named {uploaded_file.name}. Please acknowledge it.]"

        user_msg = Message.objects.create(**user_msg_params)
        session.add_message()

        # Build conversation history (last 10 messages)
        history_list = []
        recent_messages = session.messages.order_by('-timestamp')[:10]
        if recent_messages.exists():
            for msg in reversed(recent_messages):
                if msg.sender == 'user':
                    history_list.append({'role': 'user', 'content': msg.content})
                else:
                    history_list.append({'role': 'assistant', 'content': msg.content})
            logger.info(f"Built conversation history with {len(history_list)} messages")

        response_text = ""
        from_faq = False
        confidence = 0.0
        response_error = None
        suggestions = []
        
        # Handle simple greetings first
        greeting_keywords = ['hi', 'hello', 'hey', 'greetings', 'good morning', 'good afternoon', 'good evening', 'howdy']
        user_message_lower = user_message.lower().strip()
        is_greeting = any(word in user_message_lower for word in greeting_keywords)
        
        if is_greeting:
            greeting_response = """Hello! 👋 Welcome to PCDS. I'm here to help answer your questions about our institution. What would you like to know? You can ask about:

• Admission requirements and application process
• Our programs and courses
• Campus facilities and student life
• Any other inquiries"""
            response_text = format_response(greeting_response)
            from_faq = False
            confidence = 1.0
            
            # Save bot message
            bot_msg = Message.objects.create(
                session=session,
                sender='bot',
                content=response_text,
                from_faq=from_faq,
                confidence_score=confidence if from_faq else None
            )
            session.add_message()  # Increment message count for bot message
            session.update_activity()
        else:
            msg_stripped = (user_message or "").strip()
            response_text = ""
            suggestions = []
            from_faq = False
            confidence = 0.0

            # Polite closings — no model call.
            if not uploaded_file and _POLITE_CLOSURE_RE.match(msg_stripped):
                response_text = format_response(_polite_closure_reply_plain())
                suggestions = [
                    "What are the admission requirements?",
                    "What programs does PCDS offer?",
                ]
                confidence = 1.0
                bot_msg = Message.objects.create(
                    session=session,
                    sender='bot',
                    content=response_text,
                    from_faq=from_faq,
                    confidence_score=confidence if from_faq else None
                )
                session.add_message()
                session.update_activity()
            # What the bot is — still PCDS-scoped; answer without calling an LLM.
            elif not uploaded_file and _BOT_META_RE.search(msg_stripped):
                response_text = format_response(
                    "I'm the PCDS school assistant. I answer questions about Polytechnic College of "
                    "Davao del Sur (PCDS), including admissions, programs, fees, enrollment, schedules, "
                    "and school services. What would you like to know?"
                )
                suggestions = [
                    "What programs does PCDS offer?",
                    "How do I enroll?",
                    "How can I contact the school?",
                ]
                confidence = 1.0
                bot_msg = Message.objects.create(
                    session=session,
                    sender='bot',
                    content=response_text,
                    from_faq=from_faq,
                    confidence_score=confidence if from_faq else None
                )
                session.add_message()
                session.update_activity()
            # Off-topic: refuse before retrieval / LLM.
            elif not _message_is_pcds_in_scope(user_message, history_list, bool(uploaded_file)):
                response_text = format_response(_out_of_scope_reply_plain())
                suggestions = [
                    "What are the admission requirements?",
                    "What programs does PCDS offer?",
                    "How can I contact the registrar?",
                ]
                confidence = 1.0
                bot_msg = Message.objects.create(
                    session=session,
                    sender='bot',
                    content=response_text,
                    from_faq=from_faq,
                    confidence_score=confidence if from_faq else None
                )
                session.add_message()
                session.update_activity()
            else:
                # Retrieve relevant school context first, then let the selected model answer from it.
                logger.info(f"Starting response generation at {start_time}")

                try:
                    logger.info(f"Attempting document retrieval for query: '{user_message}'")
                    doc_start = time.time()
                    retrieved_context = DOC_RETRIEVER.retrieve_relevant_context(
                        user_message,
                        max_docs=3,
                        require_pdf=False
                    )
                    doc_end = time.time()
                    logger.info(f"Document retrieval took {doc_end - doc_start:.2f} seconds")
                    logger.info(f"Retrieved context length: {len(retrieved_context) if retrieved_context else 0} characters")

                    if retrieved_context:
                        logger.info(f"Context preview: {retrieved_context[:200]}...")
                        if _is_schedule_query(user_message):
                            response_text = format_response(
                                _format_pdf_retrieval_response(retrieved_context, user_message)
                            )
                            suggestions = ["When is the next enrollment?", "What are the requirements?"]
                        else:
                            # DeepSeek benefits from slightly higher temperature for creativity,
                            # Llama 3 8B is better with lower temperature for consistency.
                            temp = 0.7 if "deepseek" in model_name.lower() or "gemini" in model_name.lower() else 0.4

                            # Combine document context with file context and conversation history
                            full_context = retrieved_context
                            if file_context:
                                full_context = f"{file_context}\n\n{full_context}"

                            if "gemini" in model_name.lower():
                                client = GeminiClient(model=model_name)
                            else:
                                client = OllamaClient(model=model_name, use_rag=False)

                            # Keep local model outputs shorter for responsiveness on modest hardware.
                            if "tinyllama" in model_name.lower():
                                response_max_tokens = 160
                            elif "llama3:8b" in model_name.lower():
                                response_max_tokens = 240
                            else:
                                response_max_tokens = 500

                            gen_start = time.time()
                            generation_result = client.generate_response(
                                user_message,
                                context=full_context,
                                history=history_list,
                                temperature=temp,
                                max_tokens=response_max_tokens
                            )
                            gen_end = time.time()
                            logger.info(f"Model generation took {gen_end - gen_start:.2f} seconds")
                            response_text = format_response(
                                generation_result.get('response') or _format_pdf_retrieval_response(retrieved_context, user_message)
                            )
                            suggestions = generation_result.get('suggestions', [])
                        from_faq = False
                        confidence = 0.85
                    else:
                        # No retriever context: do not call LLM on unrelated topics — refuse instead.
                        logger.warning(f"No relevant context found for query: '{user_message}'")
                        response_text = format_response(_out_of_scope_reply_plain())
                        suggestions = [
                            "What are the admission requirements?",
                            "What programs does PCDS offer?",
                            "How can I contact the registrar?",
                        ]
                        from_faq = False
                        confidence = 1.0
                except Exception as e:
                    logger.error(f"Retrieval or generation failed: {str(e)}")
                    response_error = "Could not generate a response right now. Please try again."
                    response_text = format_response(f"Error: {response_error}")
                    from_faq = False
                    confidence = None

                # Save bot message
                db_start = time.time()
                bot_msg = Message.objects.create(
                    session=session,
                    sender='bot',
                    content=response_text,
                    from_faq=from_faq,
                    confidence_score=confidence if from_faq else None
                )
                session.add_message()  # Increment message count for bot message
                session.update_activity()  # Update activity after bot response
                db_end = time.time()
                logger.info(f"Database operations took {db_end - db_start:.2f} seconds")

        # Get suggested FAQs for follow-up (Keep empty for speed)
        suggested_faqs_list = []

        # Build and return response IMMEDIATELY
        # Title generation is handled in the background or on next request
        response_payload = {
            'success': True,
            'response': response_text,
            'from_faq': from_faq,
            'confidence': confidence,
            'message_id': bot_msg.id,
            'session_id': session.id,
            'session_title': session.title,
            'suggested_faqs': suggested_faqs_list,
            'suggestions': suggestions,
            'model': model_name,
        }
        
        # Generate title locally to avoid extra Gemini/Ollama calls per message.
        if session.total_messages >= 2 and (not session.title or session.title == 'New Chat'):
            session.title = _generate_title_from_message(user_message)
            session.save(update_fields=['title'])
            response_payload['session_title'] = session.title

        total_end = time.time()
        logger.info(f"TOTAL response time (blocking): {total_end - start_time:.2f} seconds")
        return JsonResponse(response_payload)

    except json.JSONDecodeError:
        logger.error("Invalid JSON in request body")
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        logger.error(f"Send message error: {str(e)}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        
        # Try to provide a user-friendly error message
        error_msg = str(e)
        if 'timeout' in error_msg.lower():
            error_msg = 'The AI service is responding slowly. Please try again in a moment.'
        elif 'connection' in error_msg.lower():
            error_msg = 'Unable to connect to AI service. Trying FAQ system instead.'
        
        return JsonResponse({'success': False, 'error': error_msg}, status=500)


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def submit_feedback(request):
    """Submit feedback for a message"""
    try:
        data = json.loads(request.body)
        message_id = data.get('message_id')
        is_helpful = data.get('is_helpful')
        rating = data.get('rating')  # 1-5 scale
        comment = data.get('comment', '')

        if message_id is None or is_helpful is None:
            return JsonResponse({'error': 'Missing required fields'}, status=400)

        message = get_object_or_404(Message, id=message_id, session__user=request.user)

        # Create or update feedback
        feedback, created = Feedback.objects.get_or_create(
            message=message,
            defaults={
                'is_helpful': bool(is_helpful),
                'rating': rating,
                'comment': comment
            }
        )

        if not created:
            feedback.is_helpful = bool(is_helpful)
            feedback.rating = rating
            feedback.comment = comment
            feedback.save()

        # Update message helpfulness if it's from FAQ
        if message.from_faq and hasattr(message, 'faq'):
            message.faq.update_helpfulness(bool(is_helpful))

        return JsonResponse({'success': True})

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        logger.error(f"Submit feedback error: {str(e)}")
        return JsonResponse({'error': 'Internal server error'}, status=500)


@login_required
@require_http_methods(["POST"])
def rate_conversation(request, session_id):
    """Rate an entire conversation"""
    session = get_object_or_404(ChatSession, id=session_id, user=request.user)

    rating = request.POST.get('rating')
    comment = request.POST.get('comment', '')

    if not rating or not rating.isdigit() or not (1 <= int(rating) <= 5):
        messages.error(request, 'Please provide a valid rating (1-5).')
        return redirect('chat:session_detail', session_id=session_id)

    ConversationRating.objects.create(
        session=session,
        rating=int(rating),
        comment=comment
    )

    messages.success(request, 'Thank you for your feedback!')
    return redirect('chat:session_detail', session_id=session_id)


@login_required
@require_http_methods(["POST"])
def end_session(request, session_id):
    """End a chat session"""
    session = get_object_or_404(ChatSession, id=session_id, user=request.user)

    if session.status == 'active':
        session.end_session()
        messages.success(request, 'Chat session ended successfully.')
    else:
        messages.info(request, 'Session was already ended.')

    return redirect('chat:chat_home')


@login_required
@require_http_methods(["POST", "GET"])
def create_new_session(request):
    """Create a new chat session"""
    # End any active sessions for this user
    ChatSession.objects.filter(
        user=request.user,
        status='active'
    ).update(status='ended', ended_at=timezone.now())

    # Create new session with a unique session_id
    import uuid
    session = ChatSession.objects.create(
        user=request.user,
        title='New Chat',  # Explicitly set default title
        status='active',
        session_id=f'session_{uuid.uuid4().hex[:12]}'
    )

    messages.success(request, 'New chat session started.')
    return redirect('chat:chat_home')


@login_required
@require_http_methods(["POST"])
def delete_session(request, session_id):
    """Delete a specific chat session"""
    session = get_object_or_404(ChatSession, id=session_id, user=request.user)
    session.delete()
    messages.success(request, 'Chat session deleted successfully.')
    return redirect('chat:chat_history')


@login_required
@require_http_methods(["GET"])
def get_session_messages(request, session_id):
    """API endpoint to get messages for a session (for AJAX loading)"""
    session = get_object_or_404(ChatSession, id=session_id, user=request.user)

    messages_list = session.messages.order_by('timestamp').values(
        'id', 'sender', 'content', 'timestamp', 'from_faq', 'confidence_score'
    )

    return JsonResponse({
        'success': True,
        'messages': list(messages_list)
    })


@login_required
@require_http_methods(["GET"])
def chat_analytics(request):
    """Display chat analytics for the user"""
    user = request.user

    # Basic statistics
    total_sessions = ChatSession.objects.filter(user=user).count()
    total_messages = Message.objects.filter(session__user=user).count()
    total_feedback = Feedback.objects.filter(message__session__user=user).count()

    # Message breakdown
    user_messages = Message.objects.filter(session__user=user, sender='user').count()
    bot_messages = Message.objects.filter(session__user=user, sender='bot').count()
    faq_messages = Message.objects.filter(session__user=user, sender='bot', from_faq=True).count()

    # Feedback statistics
    helpful_feedback = Feedback.objects.filter(message__session__user=user, is_helpful=True).count()
    unhelpful_feedback = Feedback.objects.filter(message__session__user=user, is_helpful=False).count()

    # Recent activity (last 30 days)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    recent_sessions = ChatSession.objects.filter(
        user=user,
        created_at__gte=thirty_days_ago
    ).count()

    context = {
        'total_sessions': total_sessions,
        'total_messages': total_messages,
        'total_feedback': total_feedback,
        'user_messages': user_messages,
        'bot_messages': bot_messages,
        'faq_messages': faq_messages,
        'helpful_feedback': helpful_feedback,
        'unhelpful_feedback': unhelpful_feedback,
        'recent_sessions': recent_sessions,
        'title': 'Chat Analytics - PCDS Chatbot'
    }

    return render(request, 'chat/chat_analytics.html', context)
