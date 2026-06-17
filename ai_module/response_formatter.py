"""
Response formatter module to clean up AI responses.
Converts asterisk-based formatting to clean bullet points and numbered lists.
"""

import re
import logging

logger = logging.getLogger(__name__)


def format_response(response: str) -> str:
    """
    Format AI response to remove asterisks and use clean bullet points/lists.

    Rules applied:
    - Remove ** bold markers and replace with clean text
    - Convert *italic* to plain text
    - Ensure each item is on its own line
    - Add blank lines between sections
    - Use simple, readable formatting
    - Preserve line breaks for proper display

    Args:
        response: Raw AI response text

    Returns:
        Formatted response text
    """
    if not response:
        return response

    # Preserve existing line breaks by normalizing them first
    response = response.replace('\r\n', '\n').replace('\r', '\n')
    
    # Step 1: Remove bold markers (**text** -> text)
    response = re.sub(r'\*\*(.+?)\*\*', r'\1', response)
    
    # Step 2: Remove italic markers (*text* -> text)
    response = re.sub(r'(?<!\*)\*([^*]+?)\*(?!\*)', r'\1', response)
    
    # Step 3: Convert + symbols to bullets
    # This handles "+ Item" -> "• Item"
    response = re.sub(r'\+\s+', '• ', response)
    
    # Step 3b: Add line breaks BEFORE bullets when they're inline
    # This handles "Text • Item • Item" -> "Text\n• Item\n• Item"
    response = re.sub(r'(?<!\n)\s+•', r'\n•', response)
    
    # Step 4: Add line breaks after headers that are followed by bullets
    # Only break on "Header: • Item" pattern
    response = re.sub(r'([A-Za-z][^:\n]*):(\s+)(?=•)', r'\1:\n', response)
    
    # Step 5: Add line breaks before section headers that appear after other content
    # Pattern: "Content) Header: content" -> "Content)\nHeader:\ncontent"
    response = re.sub(r'(\))\s+([A-Z][a-z]*[A-Za-z]*:)\s+', r'\1\n\2\n', response)
    
    # Step 6: Ensure numbered lists are on separate lines
    response = re.sub(r'(?<!\d)\s(\d+\.)(\s+)', r'\n\1\2', response)
    
    # Step 7: Split into lines and process each one
    lines = response.split('\n')
    formatted_lines = []
    
    for line in lines:
        stripped = line.strip()
        
        # Skip empty lines but preserve them for spacing
        if not stripped:
            if formatted_lines and formatted_lines[-1] != '':
                formatted_lines.append('')
            continue
        
        # Check if this is a list item
        list_match = re.match(r'^[\s]*[-•+][\s]+(.+)$', stripped)
        num_list_match = re.match(r'^[\s]*(\d+)[\s.]+(.+)$', stripped)
        is_header = stripped.endswith(':')
        
        # Add spacing before section headers
        if is_header and formatted_lines and formatted_lines[-1] != '':
            formatted_lines.append('')
        
        if list_match:
            # It's a bullet point
            content = list_match.group(1).strip()
            formatted_lines.append(f"• {content}")
        elif num_list_match:
            # It's a numbered list
            num = num_list_match.group(1)
            content = num_list_match.group(2).strip()
            formatted_lines.append(f"{num}. {content}")
        else:
            # Regular text or header
            formatted_lines.append(stripped)
    
    # Step 8: Add blank line after section headers
    enhanced_lines = []
    for i, line in enumerate(formatted_lines):
        enhanced_lines.append(line)
        # If this is a header and next line is not blank or header, add blank line
        if line.endswith(':') and i + 1 < len(formatted_lines) and formatted_lines[i + 1] != '' and not formatted_lines[i + 1].endswith(':'):
            enhanced_lines.append('')
    
    # Step 9: Clean up excessive blank lines (keep max 1 consecutive)
    final_lines = []
    previous_blank = False
    
    for line in enhanced_lines:
        if line == '':
            if not previous_blank:
                final_lines.append(line)
            previous_blank = True
        else:
            final_lines.append(line)
            previous_blank = False
    
    # Step 10: Join and clean
    formatted_response = '\n'.join(final_lines).strip()

    logger.debug(f"Response formatted successfully")

    # Ensure line breaks are preserved by replacing \n with <br> for HTML
    # But keep \n for the formatter to work with
    return formatted_response


def format_list_items(items: list) -> str:
    """
    Format a list of items as clean bullet points.
    
    Args:
        items: List of strings to format
        
    Returns:
        Formatted bullet list as string
    """
    if not items:
        return ""
    
    return "\n".join(f"• {item.strip()}" for item in items if item.strip())


def format_numbered_list(items: list) -> str:
    """
    Format a list of items as numbered list.
    
    Args:
        items: List of strings to format
        
    Returns:
        Formatted numbered list as string
    """
    if not items:
        return ""
    
    return "\n".join(f"{i+1}. {item.strip()}" for i, item in enumerate(items) if item.strip())


def format_section(title: str, items: list, numbered: bool = False) -> str:
    """
    Format a section with title and items.
    
    Args:
        title: Section title
        items: List of items for this section
        numbered: If True, use numbered list, else bullet points
        
    Returns:
        Formatted section as string
    """
    if not items:
        return ""
    
    if not title.endswith(':'):
        title = title + ':'
    
    if numbered:
        list_content = format_numbered_list(items)
    else:
        list_content = format_list_items(items)
    
    return f"{title}\n{list_content}"


# Example usage in responses
CLEAN_FEE_RESPONSE = """Registration Fees at PCDS

High School (JHS/SHS)
1. Regular Program: PHP 1,700
2. MWSP JHS: PHP 1,350
3. SHS: PHP 600

College Program
1. Regular Program: PHP 1,500

Note: These are registration fees only. For more detailed information about other charges and payment terms, please contact our Finance Office or visit the main office."""

CLEAN_ADMISSION_RESPONSE = """Admission Requirements

For High School (JHS/SHS) Applicants:
• Form 138 (Report Card)
• Birth Certificate
• Passport-size pictures (4x6)

For College Applicants:
• High School Card or Diploma
• Good Moral Certificate
• Birth Certificate
• Passport-size pictures

Please visit the Admissions Office for any additional requirements or clarification."""
