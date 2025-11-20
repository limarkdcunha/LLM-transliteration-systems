import ollama


def choose_best_transliteration(romanized_text, rule_output, llm_output):
    """
    Judge step: choose the better of rule-based vs pure LLM output.
    Returns a single Devanagari sentence.
    """
    prompt = f"""You are a Marathi language expert.

You are given:
- Original romanized Marathi: "{romanized_text}"
- Candidate A (rule-based transliteration): "{rule_output}"
- Candidate B (LLM transliteration): "{llm_output}"

Task:
1. Compare A and B for:
   - Correct spelling and vowel marks (matras)
   - Grammatical correctness
   - Naturalness in Marathi
   - Faithfulness to the original romanized sentence

2. Choose ONLY ONE final answer (either A or B). 
You may fix minor obvious typos, but you must stay as close as possible to the better candidate.

Output ONLY the final Devanagari sentence. Do not mention A or B. Do not explain your choice.
"""

    response = ollama.chat(
        model='llama3.1:8b',
        messages=[
            {'role': 'system', 'content': 'You are a precise Marathi language judge.'},
            {'role': 'user', 'content': prompt}
        ],
        options={
            'temperature': 0.0,
            'seed': 42,
            'top_k': 1,
            'num_predict': 150
        }
    )

    return response['message']['content'].strip()


def merge_transliterations_word_level(romanized_text, rule_output, llm_output):
    prompt = f"""You are a Marathi language expert.

You are given:
- Original romanized Marathi: "{romanized_text}"
- Candidate A (rule-based): "{rule_output}"
- Candidate B (LLM): "{llm_output}"

Task:
1. Split A and B into word-level units by spaces.
2. For each position, compare the corresponding words from A and B.
3. For each pair of words, choose the better one based on:
   - Correct consonants (e.g., ल vs ळ)
   - Correct vowel marks (matras) (e.g., पहिजे vs पाहिजे)
   - Grammatical and natural Marathi

IMPORTANT:
- You are allowed to take some words from A and some from B.
- Do NOT invent new words that appear in neither A nor B.
- Do NOT change the overall meaning.
- Prefer the spelling that a native Marathi speaker would consider standard.

Example (illustration only):
Romanized: "mala pahije"
A: "मल पहिजे"
B: "माळा पाहिजे"
Correct decision: use "मला" (from A, but with proper matra) and "पाहिजे" (from B) → "मला पाहिजे"

Now perform this process for the given inputs and output ONLY the final merged Devanagari sentence, nothing else.
"""

    response = ollama.chat(
        model='llama3.1:8b',
        messages=[
            {'role': 'system', 'content': 'You are a precise Marathi orthography editor.'},
            {'role': 'user', 'content': prompt}
        ],
        options={
            'temperature': 0.0,
            'seed': 42,
            'top_k': 1,
            'num_predict': 150
        }
    )

    return response['message']['content'].strip()
