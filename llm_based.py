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
                'temperature': 0.1,  # Set to 0.0 for maximum determinism
                'seed': 42
            }
        )
        
        result = json.loads(response['message']['content'])
        return result.get('devanagari', response['message']['content'])
    except Exception as e:
        return f"Error: {str(e)}"
