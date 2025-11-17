import ollama
import json

def llm_transliterate(romanized_text):
    """
    Pure LLM-based (context-aware, handles errors/ambiguity)
    """
    try:
        response = ollama.chat(
            model='llama3.1:8b',
            messages=[{
                'role': 'system',
                'content': 'You are an expert Marathi transliteration system. Convert romanized Marathi text to accurate Devanagari script.'
            }, {
                'role': 'user',
                'content': 'Convert to Devanagari: aamba ha majha favorite fruit ahe'
            }, {
                'role': 'assistant',
                'content': '{"devanagari": "आंबा हा माझा फेव्हरेट फ्रूट आहे"}'
            }, {
                'role': 'user',
                'content': f'Convert to Devanagari: {romanized_text}'
            }],
            format='json',
            options={'temperature': 0.1}
        )
        
        result = json.loads(response['message']['content'])
        return result.get('devanagari', response['message']['content'])
    except Exception as e:
        return f"Error: {str(e)}"
