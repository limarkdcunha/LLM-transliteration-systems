from rule_based import rule_based_transliterate
from llm_based import llm_transliterate
from utils import calculate_confidence

def process_sentence_with_highlights(sentence):
    """
    Process entire sentence but highlight problematic words.
    This gives users a visual cue of where to focus corrections.
    """
    words = sentence.split()
    results = []
    
    for word in words:
        rule_result = rule_based_transliterate(word)
        llm_result = llm_transliterate(word)
        
        confidence = calculate_confidence(rule_result, llm_result)
        
        results.append({
            'romanized': word,
            'rule_based': rule_result,
            'llm_corrected': llm_result,
            'confidence': confidence,
            'needs_attention': confidence < 70  # Threshold for highlighting
        })
    
    return results
