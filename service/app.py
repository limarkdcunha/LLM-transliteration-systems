from flask import Flask, request, jsonify
from flask_cors import CORS

from rule_based import rule_based_transliterate
from llm_based import llm_transliterate
from hybrid_approach import hybrid_transliterate  # your merge-based hybrid

app = Flask(__name__)
CORS(app)  # allow React dev server (localhost:3000) to call this API


@app.route("/api/transliterate", methods=["POST"])
def transliterate():
    data = request.get_json(force=True)
    text = data.get("text", "").strip()

    if not text:
        return jsonify({"error": "No text provided"}), 400

    try:
        rule_out = rule_based_transliterate(text)
        llm_out = llm_transliterate(text)
        hybrid_out = hybrid_transliterate(text)

        return jsonify({
            "input": text,
            "rule_based": rule_out,
            "llm_based": llm_out,
            "hybrid": hybrid_out,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    # Run dev server
    app.run(host="0.0.0.0", port=5001, debug=True)
