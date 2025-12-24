import re
from colorama import Fore, Style, init

# Initialize colorama
init(autoreset=True)

def log(message, color=Fore.WHITE):
    """Simple logger function."""
    try:
        print(f"{color}{message}{Style.RESET_ALL}")
    except Exception:
        print(message)

def normalize_unicode_to_ascii(text):
    """Convert Unicode characters to ASCII equivalents."""
    replacements = {
        '\u201c': '"', '\u201d': '"', '\u2018': "'", '\u2019': "'",
        '\u201b': "'", '\u2013': '-', '\u2014': '-', '\u2015': '-',
        '\u00a0': ' ', '\u2009': ' ', '\u200a': ' ', '\u2026': '...',
        '\u00b4': "'", '\u02bb': "'", '\u02bc': "'"
    }
    
    for unicode_char, ascii_char in replacements.items():
        text = text.replace(unicode_char, ascii_char)
    
    cleaned = []
    for char in text:
        if ord(char) < 128 or char in ['\n', '\r', '\t']:
            cleaned.append(char)
        else:
            cleaned.append(' ')
    
    return ''.join(cleaned)

def sanitize_code_from_model(raw_text, language="Java"):
    """Sanitize and extract code from model output based on language."""
    if raw_text is None:
        return None
    
    text = raw_text.strip()
    text = normalize_unicode_to_ascii(text)
    
    # Handle fenced code blocks
    if "```" in text:
        parts = text.split("```")
        # Try to find block matching language
        lang_keywords = {
            "Java": ["java"],
            "Python": ["python", "py"],
            "C": ["c"],
            "C++": ["cpp", "c++", "cxx"]
        }
        
        target_keywords = lang_keywords.get(language, [language.lower()])
        
        for part in parts:
            first_line = part.split('\n')[0].strip().lower()
            if any(kw == first_line for kw in target_keywords):
                text = '\n'.join(part.split('\n')[1:]).lstrip()
                break
        else:
            # Fallback: find the largest block inside backticks
            candidates = [p for p in parts if len(p.strip()) > 20]
            if candidates:
                # Filter out blocks that look like explanations (heuristically)
                text = max(candidates, key=len)
    
    # Remove common LLM artifacts
    llm_artifacts = [
        r'< begin of sentence >', r'<begin of sentence>', r'< end of sentence >',
        r'<end of sentence>', r'<\|begin_of_text\|>', r'<\|end_of_text\|>',
        r'<s>', r'</s>', r'<\|startoftext\|>', r'<\|endoftext\|>',
        r'<\|file_separator\|>', r'<\|code_start\|>', r'<\|code_end\|>'
    ]
    
    for artifact in llm_artifacts:
        text = re.sub(artifact, '', text, flags=re.IGNORECASE)
    
    # Clean up specific System.out artifacts if they leaked into code
    text = re.sub(r'System\.out\s*<[^>]+>\s*', 'System.out.', text)
    
    # Language-specific wrapping / validation
    if language == "Java":
        if "class Main" not in text:
            if "public static void main" in text:
                text = "public class Main {\n" + text + "\n}"
            # Heuristic for wrapping code into a class if missing
            elif "public class" not in text and "import" not in text:
                text = "public class Main {\n    public static void main(String[] args) {\n        " + text.replace("\n", "\n        ") + "\n    }\n}"
                
    return text.strip()

def quick_check_code_quality(code_str, language="Java"):
    """Check code quality without compilation, generalized for multiple languages."""
    if not code_str or len(code_str) < 20:
        return False, "Code too short"
    
    # Check for suspicious patterns
    suspicious = [
        "TODO:", "FIXME:", "[Your code here]", "// ... rest of",
        "// Original code", "// Explanation:", "Note that", 
        "< begin of sentence >", "<begin of sentence>",
        "< end of sentence >", "<end of sentence>"
    ]
    
    for pattern in suspicious:
        if pattern in code_str:
            return False, f"Contains suspicious pattern: {pattern}"
    
    # Basic structural check
    if code_str.count('{') != code_str.count('}'):
        return False, "Unbalanced braces"
    
    if code_str.count('(') != code_str.count(')'):
        return False, "Unbalanced parentheses"

    # Language-specific requirements
    if language == "Java":
        if "class Main" not in code_str:
            return False, "Missing 'class Main'"
        if "main(" not in code_str:
            return False, "Missing main method"
            
    elif language in ["C", "C++"]:
        if "main(" not in code_str:
            return False, "Missing main function"
            
    elif language == "Python":
        # Minimal python checks?
        pass

    trimmed = code_str.strip()
    # Check if incomplete
    if language in ["Java", "C", "C++"]:
        if trimmed and trimmed[-1] not in ['}', ';', '*', '/']:
            return False, "Code appears incomplete"
    
    return True, "OK"
