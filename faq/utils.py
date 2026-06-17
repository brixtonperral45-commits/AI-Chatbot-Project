import re
from difflib import SequenceMatcher
from .models import FAQ

def normalize_text(text):
    """Normalize text for comparison"""
    # Convert to lowercase
    text = text.lower()
    # Remove punctuation
    text = re.sub(r'[^\w\s]', '', text)
    # Remove extra spaces
    text = ' '.join(text.split())
    return text

def calculate_similarity(text1, text2):
    """Calculate similarity ratio between two texts"""
    return SequenceMatcher(None, text1, text2).ratio()

def find_faq_match(user_question, threshold=0.6):
    """
    Find matching FAQ for user question
    Returns dict with match status, answer, and faq_id
    """
    user_question_norm = normalize_text(user_question)
    
    # Increase threshold for very short queries to avoid false matches
    if len(user_question.strip()) < 5:
        threshold = max(threshold, 0.85)

    # Get all active FAQs
    faqs = FAQ.objects.filter(is_active=True)

    best_match = None
    best_score = 0

    for faq in faqs:
        # Check exact match first
        if faq.question.lower() == user_question.lower():
            return {
                'matched': True,
                'answer': faq.answer,
                'faq_id': faq.id,
                'score': 1.0,
                'method': 'exact'
            }

        # Check similarity
        faq_question_norm = normalize_text(faq.question)
        similarity = calculate_similarity(user_question_norm, faq_question_norm)

        if similarity > best_score:
            best_score = similarity
            best_match = faq

        # Check keywords
        if faq.keywords:
            keywords = [k.strip().lower() for k in faq.keywords.split(',')]
            if any(keyword in user_question.lower() for keyword in keywords):
                similarity += 0.2

        if similarity > best_score:
            best_score = similarity
            best_match = faq

    # Return best match if above threshold
    if best_match and best_score >= threshold:
        return {
            'matched': True,
            'answer': best_match.answer,
            'faq_id': best_match.id,
            'score': best_score,
            'method': 'similarity'
        }

    return {
        'matched': False,
        'answer': None,
        'faq_id': None,
        'score': best_score,
        'method': 'none'
    }

def get_suggested_faqs(user_question, limit=3, exclude_ids=None):
    """Get suggested FAQs based on user question"""
    user_question_norm = normalize_text(user_question)
    suggestions = []

    faqs = FAQ.objects.filter(is_active=True)
    if exclude_ids:
        faqs = faqs.exclude(id__in=exclude_ids)

    for faq in faqs:
        faq_question_norm = normalize_text(faq.question)
        similarity = calculate_similarity(user_question_norm, faq_question_norm)

        # Check keywords
        if faq.keywords:
            keywords = [k.strip().lower() for k in faq.keywords.split(',')]
            if any(keyword in user_question.lower() for keyword in keywords):
                similarity += 0.1

        suggestions.append({
            'faq': faq,
            'similarity': similarity
        })

    # Sort by similarity and return top ones
    suggestions.sort(key=lambda x: x['similarity'], reverse=True)
    return [s['faq'] for s in suggestions[:limit] if s['similarity'] > 0.3]
