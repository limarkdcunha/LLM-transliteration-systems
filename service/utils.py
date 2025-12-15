def calculate_confidence(rule_based_output, llm_output):
    """
    Calculate confidence score based on agreement between systems.
    Higher score = more agreement = more reliable
    """
    if rule_based_output == llm_output:
        return 100 
    
    common_chars = set(rule_based_output) & set(llm_output)
    total_chars = set(rule_based_output) | set(llm_output)
    
    if len(total_chars) == 0:
        return 0
    
    similarity = (len(common_chars) / len(total_chars)) * 100
    return int(similarity)


def detect_error_type(romanized, rule_based, llm_corrected):
    """
    Classify the type of error that occurred.
    Useful for HCI evaluation and user feedback.
    """
    if rule_based == llm_corrected:
        return "clean"
    
    # Check for common patterns
    if len(romanized.split()) != len(rule_based.split()):
        return "spacing_error"
    
    # Simple heuristics
    if any(c.isascii() and c.isalpha() for c in rule_based):
        return "code_mixing"
    
    if 'Error' in rule_based or 'Error' in llm_corrected:
        return "system_error"
    
    return "spelling_or_ambiguity"
