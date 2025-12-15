from collections import defaultdict

user_sessions = defaultdict(lambda: {
    'corrections': [],
    'preferences': {},
    'learned_corrections': {},  # Cache: romanized_word -> correct_devanagari
    'stats': {'accepted_llm': 0, 'accepted_rule': 0, 'manual_edits': 0}
})


def record_user_choice(session_id, word_data):
    """
    Track which suggestions users accept/reject.
    This can improve future suggestions within the session.
    """
    session = user_sessions[session_id]
    session['corrections'].append({
        'romanized': word_data['romanized'],
        'rule_based': word_data['rule_based'],
        'llm_suggested': word_data['llm_suggested'],
        'user_selected': word_data['user_selected'],
        'timestamp': word_data['timestamp']
    })
    
    # Cache user's final choice for this word
    romanized_lower = word_data['romanized'].lower()
    session['learned_corrections'][romanized_lower] = word_data['user_selected']
    
    # Update stats
    if word_data['user_selected'] == word_data['llm_suggested']:
        session['stats']['accepted_llm'] += 1
    elif word_data['user_selected'] == word_data['rule_based']:
        session['stats']['accepted_rule'] += 1
    else:
        session['stats']['manual_edits'] += 1
    
    return session


def get_learned_correction(session_id, romanized_word):
    """
    Check if user already corrected this word in this session.
    Returns user's correction or None.
    """
    session = user_sessions.get(session_id, {})
    learned = session.get('learned_corrections', {})
    return learned.get(romanized_word.lower())


def get_session_context(session_id):
    """
    Get user's correction history for this session.
    Can be used to personalize suggestions.
    """
    return user_sessions.get(session_id, {})


def get_session_stats(session_id):
    """
    Return statistics for evaluation purposes.
    """
    session = user_sessions.get(session_id, {})
    stats = session.get('stats', {'accepted_llm': 0, 'accepted_rule': 0, 'manual_edits': 0})
    stats['learned_words'] = len(session.get('learned_corrections', {}))
    return stats
