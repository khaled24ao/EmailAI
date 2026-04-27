import json
import re
from flask import Blueprint, request, jsonify
from backend.services.ai_service import AIService, AIServiceError
from backend.utils.logger import logger
from backend.constants import (
    VALID_TONES,
    VALID_LANGUAGES,
    MAX_TOPIC_LENGTH,
    MAX_POINTS_LENGTH,
    ERROR_TOPIC_REQUIRED,
    ERROR_TOPIC_TOO_LONG,
    ERROR_POINTS_TOO_LONG,
    ERROR_TONE_INVALID,
    ERROR_LANGUAGE_INVALID,
)

generate_bp = Blueprint("generate", __name__)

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


def validate_request_data(data):
    """Validate and sanitize request data.
    
    Args:
        data: Dictionary containing request data
        
    Returns:
        Tuple of (sanitized_data, error_tuple) where error_tuple is None if valid
    """
    if not data or not data.get("topic"):
        return None, (400, {"error": ERROR_TOPIC_REQUIRED})
    
    topic = data.get("topic", "")
    tone = data.get("tone", "professional")
    points = data.get("points", "")
    language = data.get("language", "en")
    
    # Validate topic length (before sanitization)
    if len(topic) > MAX_TOPIC_LENGTH:
        return None, (400, {"error": ERROR_TOPIC_TOO_LONG})
    
    # Validate tone
    if tone not in VALID_TONES:
        return None, (400, {"error": ERROR_TONE_INVALID.format(valid_tones=', '.join(VALID_TONES))})
    
    # Validate points length (before sanitization)
    if len(points) > MAX_POINTS_LENGTH:
        return None, (400, {"error": ERROR_POINTS_TOO_LONG})
    
    # Validate language
    if language not in VALID_LANGUAGES:
        return None, (400, {"error": ERROR_LANGUAGE_INVALID.format(valid_languages=', '.join(VALID_LANGUAGES))})
    
    # Sanitize inputs after validation
    topic_sanitized = sanitize_input(topic, MAX_TOPIC_LENGTH)
    points_sanitized = sanitize_input(points, MAX_POINTS_LENGTH)
    
    return {
        "topic": topic_sanitized,
        "tone": tone,
        "points": points_sanitized,
        "language": language,
    }, None


def build_prompt(topic, tone, points, language):
    """Build the AI generation prompt.
    
    Args:
        topic: Email topic
        tone: Email tone
        points: Key points to include
        language: Language for the email
        
    Returns:
        Formatted prompt string
    """
    return f"""Write a JSON object only, no markdown, no explanation. Format: {{"subject":"...","body":"...","word_count":N}}
Topic: {topic}
Tone: {tone}
Key points: {points}
Language: {language}"""


def parse_ai_response(response_text):
    """Parse and validate AI response.
    
    Args:
        response_text: Raw text response from AI
        
    Returns:
        Dictionary with subject, body, and word_count
        
    Raises:
        ValueError: If response is invalid or missing required fields
    """
    if not response_text or not response_text.strip():
        raise ValueError("Empty response")
    
    clean_response = extract_json(response_text)
    
    try:
        result = json.loads(clean_response)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON: {e}")
    
    required_fields = ["subject", "body", "word_count"]
    for field in required_fields:
        if field not in result:
            raise ValueError(f"Missing required field: {field}")
    
    return result


@generate_bp.route("/api/v1/generate", methods=["POST"])
def generate():
    # Check content type - if not JSON, return 415
    if request.content_type and "application/json" not in request.content_type:
        return jsonify({
            "success": False,
            "error": "Content-Type must be application/json",
            "status": 415
        }), 415
    
    try:
        data = request.get_json() or {}
    except Exception:
        return jsonify({
            "success": False,
            "error": "Invalid JSON data",
            "status": 400
        }), 400
    
    # Validate request data
    validated, error = validate_request_data(data)
    if error:
        return jsonify({"success": False, "error": error[1]["error"], "status": error[0]}), error[0]
    
    topic = validated["topic"]
    tone = validated["tone"]
    points = validated["points"]
    language = validated["language"]

    prompt = build_prompt(topic, tone, points, language)

    try:
        ai_service = AIService()
        response = ai_service.generate(prompt)
        logger.info("Email generated successfully")

        try:
            result = parse_ai_response(response)
        except (json.JSONDecodeError, ValueError) as e:
            logger.error(f"Failed to parse AI response: {e}")
            return jsonify({
                "success": False,
                "error": "Failed to generate valid email response",
                "status": 500
            }), 500

        return jsonify({
            "success": True,
            "status": 200,
            "message": "Email generated successfully",
            "data": result
        }), 200
        
    except AIServiceError as e:
        logger.error(f"AIService error: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "status": 500
        }), 500
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return jsonify({
            "success": False,
            "error": "Internal server error",
            "status": 500
        }), 500