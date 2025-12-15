import ollama
import json
from prompt import get_prompt_messages_for_pure_llm

def llm_transliterate(romanized_text):
    """
    Pure LLM-based with fixed seed and STRICT prompt
    """
    try:
        response = ollama.chat(
            model='llama3.1:8b',
            messages=get_prompt_messages_for_pure_llm(romanized_text),
            format='json',
            options={
                'temperature': 0.1,
                'seed': 42
            }
        )
        
        result = json.loads(response['message']['content'])
        return result.get('devanagari', response['message']['content'])
    except Exception as e:
        return f"Error: {str(e)}"


def llm_transliterate_word_with_context(word, previous_words_context):
    """
    Transliterate a single word with context from previously corrected words.
    This helps resolve ambiguities like "mala" vs "माला".
    """
    try:
        context_string = " ".join([w.get('devanagari', '') for w in previous_words_context])
        
        messages = [
            {
                'role': 'system',
                'content': '''You are an expert Marathi transliteration system. Convert a single romanized Marathi word to Devanagari, using previous context to resolve ambiguities.
Guidelines:
- Use context to disambiguate words
- Handle spelling variations
- Preserve English loanwords if appropriate
- Apply correct vowel marks and schwa deletion
Respond with JSON: {"devanagari": "output", "confidence": 0-100}'''
            },
            {
                'role': 'user',
                'content': f'Previous context: {context_string}\nConvert word to Devanagari: {word}'
            }
        ]
        
        response = ollama.chat(
            model='llama3.1:8b',
            messages=messages,
            format='json',
            options={'temperature': 0.1, 'seed': 42}
        )
        
        result = json.loads(response['message']['content'])
        return {
            'devanagari': result.get('devanagari', word),
            'confidence': result.get('confidence', 50)
        }
    except Exception as e:
        return {'devanagari': word, 'confidence': 0, 'error': str(e)}


def generate_word_alternatives(word, previous_context, num_alternatives=3):
    """
    Generate multiple transliteration alternatives for a single word.
    Users can choose from these options.
    """
    try:
        context_string = " ".join([w.get('devanagari', '') for w in previous_context])
        
        messages = [
            {
                'role': 'system',
                'content': f'''You are an expert Marathi transliteration system. Provide {num_alternatives} different valid transliterations for the romanized word, ranked by likelihood.
Consider: spelling variations, phonetic ambiguities, and contextual fit.
Respond with JSON: {{"alternatives": [{{"devanagari": "option1", "confidence": 95, "reason": "most common"}}, ...]}}'''
            },
            {
                'role': 'user',
                'content': f'Context: {context_string}\nWord: {word}'
            }
        ]
        
        response = ollama.chat(
            model='llama3.1:8b',
            messages=messages,
            format='json',
            options={'temperature': 0.3, 'seed': 42}  # Slightly higher temp for variety
        )
        
        result = json.loads(response['message']['content'])
        return result.get('alternatives', [])
    except Exception as e:
        return [{'devanagari': word, 'confidence': 0, 'reason': f'Error: {str(e)}'}]
