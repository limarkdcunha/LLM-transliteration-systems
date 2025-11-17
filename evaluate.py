import csv
import sys
import io

from hybrid_approach import hybrid_transliterate
from llm_based import llm_transliterate
from rule_based import rule_based_transliterate

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def evaluate_all_systems(test_cases, expected_outputs=None):
    """
    Compare all three approaches on test dataset
    """
    results = []
    
    for i, test in enumerate(test_cases):
        print(f"\n{'='*70}")
        print(f"Test Case {i+1}: {test}")
        print('='*70)
        
        # Run all three systems
        rule_output = rule_based_transliterate(test)
        llm_output = llm_transliterate(test)
        hybrid_output = hybrid_transliterate(test)
        # hybrid_output = ""
        
        print(f"Rule-Based:  {rule_output}")
        print(f"Pure LLM:    {llm_output}")
        print(f"Hybrid:      {hybrid_output}")
        
        result = {
            'input': test,
            'rule_based': rule_output,
            'llm_based': llm_output,
            'hybrid': hybrid_output
        }
        
        # if expected_outputs and i < len(expected_outputs):
        #     result['expected'] = expected_outputs[i]
        #     print(f"Expected:    {expected_outputs[i]}")
        
        results.append(result)
    
    return results

def save_results(results, filename='evaluation_results.csv'):
    """
    Save results to CSV for analysis
    """
    with open(filename, 'w', encoding='utf-8', newline='') as f:
        fieldnames = ['input', 'rule_based', 'llm_based', 'hybrid']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)
    print(f"\n✓ Results saved to {filename}")

