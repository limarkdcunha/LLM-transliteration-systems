
def get_prompt_messages_for_pure_llm(romanized_text):
    messages = [
        {
            'role': 'system',
            'content': '''You are an expert Marathi transliteration system. Convert romanized Marathi (Latin script) to accurate Devanagari.

Guidelines:
- Handle spelling/pronunciation variations and phonetic inconsistencies.
- Preserve vowel marks (matras), apply correct schwa deletion.
- Accurately handle Marathi words, code-mixed English, and ambiguous cases.
- Output must be grammatical and contextually appropriate.

Respond with a JSON object: {"devanagari": "your output"}'''
        },
        {
            'role': 'user',
            'content': 'Convert to Devanagari: tu kuthlya shahar madhye rahatos?'
        },
        {
            'role': 'assistant',
            'content': '{"devanagari": "तु कुठल्या शहरामध्ये राहतोस?"}'
        },
        {
            'role': 'user',
            'content': 'Convert to Devanagari: ti sagli uttare yogya ahet'
        },
        {
            'role': 'assistant',
            'content': '{"devanagari": "ती सगळी उत्तरे योग्य आहेत"}'
        },
        {
            'role': 'user',
            'content': 'Convert to Devanagari: majhya kade ek mothe ghar aahe'
        },
        {
            'role': 'assistant',
            'content': '{"devanagari": "माझ्याकडे एक मोठे घर आहे"}'
        },
        {
            'role': 'user',
            'content': 'Convert to Devanagari: kal paryant tu kiti pustake vachli?'
        },
        {
            'role': 'assistant',
            'content': '{"devanagari": "कालपर्यंत तू किती पुस्तके वाचली?"}'
        },
        {
            'role': 'user',
            'content': f'Convert to Devanagari: {romanized_text}'
        }
    ]
    
    return messages
