import json
import re
from flask import Blueprint, request, jsonify
from backend.services.ai_service import AIService, AIServiceError
from backend.utils.logger import logger

generate_bp = Blueprint("generate", __name__)

VALID_TONES = ["professional", "friendly", "formal"]
VALID_LANGUAGES = ["en", "ar"]


def sanitize_input(text, max_length):
    if not text:
        return ""
    text = re.sub(r'[{}]', '', text)
    return text.strip()[:max_length]


def extract_json(text):
    text = text.strip()
    text = re.sub(r'^```json\s*', '', text)
    text = re.sub(r'^```\s*', '', text)
    text = re.sub(r'```$', '', text)
    text = re.sub(r"^Here's.*?:\n\n", "", text)
    text = re.sub(r"\n\n.*", "", text)
    text = text.replace('\n', '\\n').replace('\r', '')
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if match:
        return match.group(0)
    return text.strip()


@generate_bp.route("/api/v1/generate", methods=["POST"])
def generate():
    data = request.get_json() or {}
    raw_topic = data.get("topic", "")
    raw_points = data.get("points", "")
    
    if not raw_topic:
        return jsonify({"error": "Topic is required"}), 400
    
    if len(raw_topic) > 200:
        return jsonify({"error": "Topic must be 200 characters or less"}), 400
    
    if len(raw_points) > 500:
        return jsonify({"error": "Points must be 500 characters or less"}), 400

    topic = sanitize_input(raw_topic, 200)
    tone = data.get("tone", "professional")
    points = sanitize_input(raw_points, 500)
    language = data.get("language", "en")

    if len(topic) > 200:
        return jsonify({"error": "Topic must be 200 characters or less"}), 400

    if tone not in VALID_TONES:
        return jsonify({"error": f"Tone must be one of: {', '.join(VALID_TONES)}"}), 400

    if len(points) > 500:
        return jsonify({"error": "Points must be 500 characters or less"}), 400

    if language not in VALID_LANGUAGES:
        return jsonify({"error": f"Language must be one of: {', '.join(VALID_LANGUAGES)}"}), 400

    prompt = f"""Write a JSON object only, no markdown, no explanation. Format: {{"subject":"...","body":"...","word_count":N}}
Topic: {topic}
Tone: {tone}
Key points: {points}
Language: {language}"""

    try:
        ai_service = AIService()
        response = ai_service.generate(prompt)
        logger.info("Email generated successfully")

        try:
            clean_response = extract_json(response)
            result = json.loads(clean_response)
        except (json.JSONDecodeError, Exception) as e:
            logger.error(f"Failed to parse AI response: {e}")
            return jsonify({"error": "Failed to generate valid email"}), 500

        if not all(k in result for k in ["subject", "body", "word_count"]):
            return jsonify({"error": "Invalid response format"}), 500

        return jsonify(result)
    except AIServiceError as e:
        logger.error(f"AIService error: {e}")
        return jsonify({"error": str(e)}), 500
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return jsonify({"error": "Internal server error"}), 500