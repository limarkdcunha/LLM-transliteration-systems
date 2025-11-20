from evaluate import evaluate_all_systems, save_results


def main():
    # Test cases covering different error types
    test_cases = [
        # Clean cases
        "namaste kasa aahes",
        
        # Spelling variations
        "maala book paije",  # Missing 'h' - LLM should fix
        
        # Code-mixing
        "Majha avadata fruit aamba ahe",  # Should keep 'fruit is' in English
        
        # Ambiguous
        "mala pahije",  # मला vs माला - needs context
        
        # Casual/abbreviated
        "kuthe chala ahes tu",
        
        # Loanwords
        "mi school la jato", 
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
