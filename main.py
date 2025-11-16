import sys
import io

# Force UTF-8 encoding for output
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import subprocess
import json


def transliterate_marathi(romanized_text):
    """
    Pure LLM approach: Romanized Marathi -> Devanagari + English translation
    """
    
    prompt = f"""You are a Marathi transliteration expert. Convert the following romanized Marathi text to Devanagari script and provide an English translation.

    Romanized Marathi input: {romanized_text}

    Respond in JSON format only:
    {{
        "devanagari": "the text in Devanagari script",
        "english": "English translation"
    }}"""
    
    # Call Ollama - FIXED: Changed from llama3.2:7b to llama3.2:3b
    result = subprocess.run(
        ['ollama', 'run', 'llama3.2:3b', prompt],  # Changed this line
        capture_output=True,
        text=True
    )
    
    return result.stdout


def main():
    # Test examples
    test_cases = [
        "kuthe chala ashes tu?"
    ]

    for test in test_cases:
        print(f"\nInput: {test}")
        print(f"Output: {transliterate_marathi(test)}")

    with open('output.txt', 'w', encoding='utf-8') as f:
        for test in test_cases:
            devanagari = transliterate_marathi(test)
            f.write(f"Input:  {test}\n")
            f.write(f"Output: {devanagari}\n\n")
    
    print("\n✓ Results also saved to output.txt")


if __name__ == "__main__":
    main()
