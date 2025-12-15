from flask import Flask, request, jsonify
from flask_cors import CORS
from rule_based import rule_based_transliterate
from llm_based import llm_transliterate, llm_transliterate_word_with_context, generate_word_alternatives
from utils import calculate_confidence, detect_error_type
from session import record_user_choice, get_session_context, get_session_stats, get_learned_correction
from batch_processor import process_sentence_with_highlights
import uuid

app = Flask(__name__)
CORS(app)


@app.route('/api/transliterate-word', methods=['POST'])
def transliterate_single_word():
    """
    Transliterate a single word with context from previous words.
    Uses learned corrections from session if available.
    """
    data = request.json
    word = data.get('word', '').strip()
    previous_context = data.get('previousContext', [])
    session_id = data.get('sessionId')
    
    if not word:
        return jsonify({'error': 'No word provided'}), 400
    
    # Check if user already corrected this word
    learned = get_learned_correction(session_id, word) if session_id else None
    
    # Get both outputs
    rule_result = rule_based_transliterate(word)
    llm_result = llm_transliterate_word_with_context(word, previous_context, learned)
    
    confidence = calculate_confidence(rule_result, llm_result.get('devanagari', ''))
    error_type = detect_error_type(word, rule_result, llm_result.get('devanagari', ''))
    
    return jsonify({
        'romanized': word,
        'rule_based': rule_result,
        'llm_corrected': llm_result.get('devanagari', ''),
        'llm_confidence': llm_result.get('confidence', 50),
        'agreement_confidence': confidence,
        'error_type': error_type,
        'needs_attention': confidence < 70,
        'learned': llm_result.get('learned', False)
    })


@app.route('/api/word-alternatives', methods=['POST'])
def get_word_alternatives():
    """
    Get multiple transliteration alternatives for user to choose from.
    Includes learned correction if available.
    """
    data = request.json
    word = data.get('word', '').strip()
    previous_context = data.get('previousContext', [])
    num_alternatives = data.get('numAlternatives', 3)
    session_id = data.get('sessionId')
    
    if not word:
        return jsonify({'error': 'No word provided'}), 400
    
    # Check if user corrected this before
    learned = get_learned_correction(session_id, word) if session_id else None
    
    # Rule-based as first option
    rule_result = rule_based_transliterate(word)
    
    # LLM alternatives (may include learned)
    llm_alternatives = generate_word_alternatives(word, previous_context, num_alternatives, learned)
    
    # Combine and deduplicate
    all_alternatives = [{'devanagari': rule_result, 'source': 'rule-based', 'confidence': 80}]
    all_alternatives.extend([{**alt, 'source': alt.get('source', 'llm')} for alt in llm_alternatives])
    
    # Remove duplicates
    seen = set()
    unique_alternatives = []
    for alt in all_alternatives:
        if alt['devanagari'] not in seen:
            seen.add(alt['devanagari'])
            unique_alternatives.append(alt)
    
    return jsonify({'alternatives': unique_alternatives[:num_alternatives + (1 if learned else 0)]})


@app.route('/api/process-sentence', methods=['POST'])
def process_full_sentence():
    """
    Process entire sentence and highlight problematic words.
    """
    data = request.json
    sentence = data.get('text', '').strip()
    
    if not sentence:
        return jsonify({'error': 'No text provided'}), 400
    
    results = process_sentence_with_highlights(sentence)
    
    return jsonify({
        'words': results,
        'total_words': len(results),
        'attention_needed': sum(1 for r in results if r['needs_attention'])
    })


@app.route('/api/record-choice', methods=['POST'])
def record_choice():
    """
    Record user's correction choice for learning and evaluation.
    """
    data = request.json
    session_id = data.get('sessionId', str(uuid.uuid4()))
    
    word_data = {
        'romanized': data.get('romanized'),
        'rule_based': data.get('ruleBased'),
        'llm_suggested': data.get('llmSuggested'),
        'user_selected': data.get('userSelected'),
        'timestamp': data.get('timestamp')
    }
    
    session = record_user_choice(session_id, word_data)
    
    return jsonify({
        'sessionId': session_id,
        'recorded': True,
        'stats': session['stats']
    })


@app.route('/api/session-stats/<session_id>', methods=['GET'])
def get_stats(session_id):
    """
    Get evaluation statistics for a user session.
    """
    stats = get_session_stats(session_id)
    return jsonify(stats)


@app.route('/api/transliterate', methods=['POST'])
def transliterate_full():
    """
    Full sentence transliteration (keep for comparison mode).
    """
    data = request.json
    text = data.get('text', '').strip()
    
    if not text:
        return jsonify({'error': 'No text provided'}), 400
    
    rule_result = rule_based_transliterate(text)
    llm_result = llm_transliterate(text)
    
    return jsonify({
        'input': text,
        'rule_based': rule_result,
        'llm_based': llm_result
    })


if __name__ == '__main__':
    app.run(debug=True, port=5001)
