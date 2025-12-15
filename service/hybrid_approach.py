from choose import choose_best_transliteration, merge_transliterations_word_level
from llm_based import llm_transliterate
from rule_based import rule_based_transliterate


def hybrid_transliterate(romanized_text):
    rule_output = rule_based_transliterate(romanized_text)
    llm_output = llm_transliterate(romanized_text)  # pure LLM (romanized → Devanagari)
    final_output = merge_transliterations_word_level(romanized_text, rule_output, llm_output)
    return final_output
