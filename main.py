# import sys
# import io

# # Force UTF-8 encoding for output
# sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# import subprocess
# import json


# def transliterate_marathi(romanized_text):
    # """
    # Pure LLM approach: Romanized Marathi -> Devanagari + English translation
    # """
    
    # prompt = f"""You are a Marathi transliteration expert. Convert the following romanized Marathi text to Devanagari script and provide an English translation.

    # Romanized Marathi input: {romanized_text}

    # Respond in JSON format only:
    # {{
    #     "devanagari": "the text in Devanagari script",
    #     "english": "English translation"
    # }}"""
    
    # # Call Ollama - FIXED: Changed from llama3.2:7b to llama3.2:3b
    # result = subprocess.run(
    #     ['ollama', 'run', 'llama3.2:3b', prompt],  # Changed this line
    #     capture_output=True,
    #     text=True
    # )
    
    # return result.stdout


from evaluate import evaluate_all_systems, save_results


def main():
    # Test cases covering different error types
    test_cases = [
        # Clean cases
        "namaste kasa aahes",
        
        # Spelling variations
        "mala aamba paije",  # Missing 'h' - LLM should fix
        
        # Code-mixing
        "Majahe avadata fruit is aamba",  # Should keep 'fruit is' in English
        
        # Ambiguous
        "mala pahije",  # मला vs माला - needs context
        
        # Casual/abbreviated
        "kuthe chala ahes tu",
        
        # Loanwords
        "mi school la jato",  # 'school' handling
    ]
    
    print("MARATHI TRANSLITERATION SYSTEM COMPARISON")
    print("Rule-Based vs Pure LLM vs Hybrid")
    print("="*70)
    
    results = evaluate_all_systems(test_cases)
    save_results(results)
    
    print("\n" + "="*70)
    print("EVALUATION COMPLETE")
    print("="*70)

if __name__ == "__main__":
    main()
