import json
import ollama
from llm_based import llm_transliterate
from rule_based import rule_based_transliterate


def is_corrupted(devanagari_text, romanized_input):
    """
    Advanced corruption detection for rule-based Devanagari output
    Returns True if output is likely corrupted/unusable
    """
    if not devanagari_text or len(devanagari_text) < 2:
        return True
    
    # Strip spaces for analysis
    text_no_spaces = devanagari_text.replace(' ', '')
    
    # 1. Starts with dependent vowel mark (major error indicator)
    dependent_vowels = ['ं', 'ः', 'ँ', 'ा', 'ि', 'ी', 'ु', 'ू', 'ृ', 'े', 'ै', 'ो', 'ौ', '्']
    if text_no_spaces and text_no_spaces[0] in dependent_vowels:
        print(f"  [Corruption: Starts with dependent vowel mark '{text_no_spaces[0]}']")
        return True
    
    # 2. Count ratio of dependent vowels to total characters
    vowel_mark_count = sum(1 for char in text_no_spaces if char in dependent_vowels)
    consonant_count = sum(1 for char in text_no_spaces if '\u0915' <= char <= '\u0939')  # क to ह
    
    if consonant_count == 0:  # No consonants at all
        print(f"  [Corruption: No consonants found]")
        return True
    
    vowel_ratio = vowel_mark_count / len(text_no_spaces) if len(text_no_spaces) > 0 else 0
    if vowel_ratio > 0.6:  # More than 60% vowel marks is suspicious
        print(f"  [Corruption: Too many vowel marks - {vowel_ratio:.0%}]")
        return True
    
    # 3. Check for excessive consecutive dependent vowels
    max_consecutive = 0
    current_consecutive = 0
    for char in text_no_spaces:
        if char in dependent_vowels:
            current_consecutive += 1
            max_consecutive = max(max_consecutive, current_consecutive)
        else:
            current_consecutive = 0
    
    if max_consecutive > 2:  # More than 2 vowel marks in a row
        print(f"  [Corruption: {max_consecutive} consecutive vowel marks]")
        return True
    
    # 4. Extreme length mismatch
    # Devanagari should be roughly 50-150% of romanized length
    length_ratio = len(text_no_spaces) / len(romanized_input.replace(' ', ''))
    if length_ratio < 0.4 or length_ratio > 2.0:
        print(f"  [Corruption: Extreme length mismatch - ratio {length_ratio:.2f}]")
        return True
    
    # 5. Check for invalid character sequences
    # Halant (्) should not appear at start or end
    if text_no_spaces.startswith('्') or text_no_spaces.endswith('्'):
        print(f"  [Corruption: Halant at boundary]")
        return True
    
    # 6. Count standalone independent vowels (should have some)
    independent_vowels = ['अ', 'आ', 'इ', 'ई', 'उ', 'ऊ', 'ए', 'ऐ', 'ओ', 'औ']
    independent_count = sum(1 for char in text_no_spaces if char in independent_vowels)
    total_chars = len(text_no_spaces)
    
    # For reasonably long text, should have at least some independent vowels
    if total_chars > 10 and independent_count == 0 and consonant_count > 5:
        print(f"  [Corruption: No independent vowels in long text]")
        return True
    
    # 7. Check consonant-to-character ratio (too low indicates corruption)
    consonant_ratio = consonant_count / len(text_no_spaces) if len(text_no_spaces) > 0 else 0
    if consonant_ratio < 0.2:  # Less than 20% consonants is suspicious
        print(f"  [Corruption: Too few consonants - {consonant_ratio:.0%}]")
        return True
    
    print(f"  [Quality check: Output appears valid]")
    return False

def hybrid_transliterate(romanized_text):
    """
    Hybrid: Rule-based baseline → LLM correction
    Returns a single corrected Devanagari sentence (NOT JSON)
    """
    # Step 1: Rule-based transliteration (fast baseline)
    rule_output = rule_based_transliterate(romanized_text)
    
    # Step 2: LLM corrects the rule-based output
    if is_corrupted(rule_output,romanized_text):
        print(f"  [Routing: Rule-based output corrupted, using pure LLM]")
        # Fall back to pure LLM when rule-based fails badly
        return llm_transliterate(romanized_text)
    else:
        print("Output not corrupted thus building upon rule based")
        try:
            response = ollama.chat(
                model='llama3.1:8b',
                messages=[{
                    'role': 'system',
                    'content': '''You are a Marathi text correction expert. You receive Devanagari text from a rule-based system that may have errors.

    Correct spelling mistakes, fix missing vowel marks, resolve ambiguous words using context.

    Output ONLY the corrected Devanagari sentence. Do not use JSON format. Just the corrected text.'''
                }, {
                    'role': 'user',
                    'content': '''Original romanized: aamba ha majha favorite fruit ahe
    Rule-based output: आम्ब ह मझ फवोरिते फ्रुइत् आहे'''
                }, {
                    'role': 'assistant',
                    'content': 'आंबा हा माझा फेव्हरेट फ्रूट आहे'
                }, {
                    'role': 'user',
                    'content': f'''Original romanized: {romanized_text}
    Rule-based output: {rule_output}'''
                }],
                options={'temperature': 0.1, 'num_predict': 150}
            )
            
            # Extract corrected text
            corrected = response['message']['content'].strip()
            
            # Remove JSON formatting if model still returns it
            if corrected.startswith("{"):
                try:
                    parsed = json.loads(corrected)
                    if isinstance(parsed, dict):
                        corrected = list(parsed.values())[0] if parsed else corrected
                except:
                    pass
            
            return corrected
            
        except Exception as e:
            return rule_output  # Fallback to rule-based