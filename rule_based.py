from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate

def rule_based_transliterate(romanized_text):
    """
    Pure rule-based using ITRANS (deterministic, no context)
    """
    try:
        return transliterate(romanized_text, sanscript.ITRANS, sanscript.DEVANAGARI)
    except Exception as e:
        return f"Error: {str(e)}"
