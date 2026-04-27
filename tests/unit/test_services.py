"""Unit tests for backend services and utilities."""

import pytest
import re
from unittest.mock import Mock, patch, MagicMock

from backend.services.ai_service import AIService, AIServiceError
from backend.constants import (
    AI_DEFAULT_MODEL,
    AI_DEFAULT_TEMPERATURE,
    AI_DEFAULT_MAX_TOKENS,
    VALID_TONES,
    VALID_LANGUAGES,
)
from backend.routes.generate import (
    sanitize_input,
    extract_json,
    validate_request_data,
    build_prompt,
    parse_ai_response,
)

class TestSanitizeInput:
    def test_empty_input_returns_empty_string(self):
        result = sanitize_input(None, 100)
        assert result == ""
    def test_empty_string_returns_empty_string(self):
        result = sanitize_input("", 100)
        assert result == ""
    def test_removes_curly_braces(self):
        result = sanitize_input("Hello {world}", 100)
        assert result == "Hello world"
    def test_removes_multiple_curly_braces(self):
        result = sanitize_input("{a}{b}{c}", 100)
        assert result == "abc"
    def test_truncates_to_max_length(self):
        result = sanitize_input("Hello World!", 5)
        assert result == "Hello"
    def test_strips_whitespace(self):
        result = sanitize_input("  hello  ", 100)
        assert result == "hello"
    def test_returns_stripped_string(self):
        result = sanitize_input("  test  ", 100)
        assert result == "test"
    def test_none_input_with_max_length(self):
        result = sanitize_input(None, 50)
        assert result == ""
    def test_exact_length_preserved(self):
        result = sanitize_input("abcde", 5)
        assert result == "abcde"

class TestExtractJson:
    def test_plain_json_passes_through(self):
        json_str = '{"key": "value"}'
        result = extract_json(json_str)
        assert result == json_str
    def test_strips_json_markdown_code_block(self):
        input_text = '```json\n{"key": "value"}\n```'
        result = extract_json(input_text)
        assert "key" in result
        assert "value" in result
    def test_strips_plain_code_block(self):
        input_text = '```\n{"key": "value"}\n```'
        result = extract_json(input_text)
        assert "key" in result
    def test_handles_here_prefix(self):
        input_text = "Here's the result:\n\n{\"key\": \"value\"}"
        result = extract_json(input_text)
        assert "key" in result
    def test_finds_json_in_larger_text(self):
        input_text = 'Some text before {"key": "value"} and after'
        result = extract_json(input_text)
        assert "key" in result
    def test_preserves_escaped_newlines(self):
        input_text = '{"key": "value\\nmore"}'
        result = extract_json(input_text)
        assert "\\n" in result
    def test_strips_multiline_extra_text(self):
        input_text = "Text\n\nMore text\n{\"key\": \"value\"}"
        result = extract_json(input_text)
        assert "key" in result
    def test_returns_stripped_string(self):
        result = extract_json('  {"a": 1}  ')
        assert result == '{"a": 1}'
    def test_no_json_returns_stripped_input(self):
        result = extract_json("just some text")
        assert result == "just some text"
    def test_nested_braces_json(self):
        input_text = '{"outer": {"inner": "value"}}'
        result = extract_json(input_text)
        assert "outer" in result
        assert "inner" in result

class TestValidateRequestData:
    def test_valid_data_returns_sanitized(self):
        data = {"topic": "Meeting", "tone": "professional", "points": "Discuss project", "language": "en"}
        result, error = validate_request_data(data)
        assert error is None
        assert result is not None
        assert result["topic"] == "Meeting"
    def test_missing_topic_returns_error(self):
        result, error = validate_request_data({})
        assert error is not None
        status, payload = error
        assert status == 400
    def test_empty_topic_returns_error(self):
        result, error = validate_request_data({"topic": ""})
        assert error is not None
    def test_topic_too_long_returns_error(self):
        result, error = validate_request_data({"topic": "A" * 201})
        assert error is not None
        status, _ = error
        assert status == 400
    def test_valid_topic_at_max_length(self):
        data = {"topic": "A" * 200}
        result, error = validate_request_data(data)
        assert error is None
    def test_default_tone_is_professional(self):
        data = {"topic": "Test"}
        result, error = validate_request_data(data)
        assert result["tone"] == "professional"
    def test_invalid_tone_returns_error(self):
        data = {"topic": "Test", "tone": "invalid"}
        result, error = validate_request_data(data)
        assert error is not None
    def test_valid_tone_professional(self):
        data = {"topic": "Test", "tone": "professional"}
        result, error = validate_request_data(data)
        assert error is None
    def test_valid_tone_friendly(self):
        data = {"topic": "Test", "tone": "friendly"}
        result, error = validate_request_data(data)
        assert error is None
    def test_valid_tone_formal(self):
        data = {"topic": "Test", "tone": "formal"}
        result, error = validate_request_data(data)
        assert error is None
    def test_default_language_is_en(self):
        data = {"topic": "Test"}
        result, error = validate_request_data(data)
        assert result["language"] == "en"
    def test_invalid_language_returns_error(self):
        data = {"topic": "Test", "language": "fr"}
        result, error = validate_request_data(data)
        assert error is not None
    def test_valid_language_ar(self):
        data = {"topic": "Test", "language": "ar"}
        result, error = validate_request_data(data)
        assert error is None
    def test_valid_language_en(self):
        data = {"topic": "Test", "language": "en"}
        result, error = validate_request_data(data)
        assert error is None
    def test_empty_points_allowed(self):
        data = {"topic": "Test", "points": ""}
        result, error = validate_request_data(data)
        assert error is None
    def test_none_points_handled(self):
        data = {"topic": "Test"}
        result, error = validate_request_data(data)
        assert error is None
    def test_points_too_long_returns_error(self):
        data = {"topic": "Test", "points": "A" * 501}
        result, error = validate_request_data(data)
        assert error is not None
    def test_points_at_max_length_allowed(self):
        data = {"topic": "Test", "points": "A" * 500}
        result, error = validate_request_data(data)
        assert error is None
    def test_topic_sanitized_in_result(self):
        data = {"topic": "  {bad} topic  "}
        result, error = validate_request_data(data)
        assert "{" not in result["topic"]
    def test_points_sanitized_in_result(self):
        data = {"topic": "Test", "points": "{remove}"}
        result, error = validate_request_data(data)
        assert "{" not in result["points"]

class TestBuildPrompt:
    def test_prompt_contains_topic(self):
        prompt = build_prompt("Meeting", "professional", "Discuss", "en")
        assert "Topic: Meeting" in prompt
    def test_prompt_contains_tone(self):
        prompt = build_prompt("Meeting", "professional", "Discuss", "en")
        assert "Tone: professional" in prompt
    def test_prompt_contains_points(self):
        prompt = build_prompt("Meeting", "professional", "Discuss project", "en")
        assert "Key points: Discuss project" in prompt
    def test_prompt_contains_language(self):
        prompt = build_prompt("Meeting", "professional", "Discuss", "en")
        assert "Language: en" in prompt
    def test_prompt_contains_json_format_instruction(self):
        prompt = build_prompt("M", "p", "D", "en")
        assert "JSON object" in prompt
    def test_prompt_all_fields(self):
        prompt = build_prompt("Topic", "friendly", "Point1", "ar")
        assert "Topic: Topic" in prompt
        assert "Tone: friendly" in prompt
        assert "Key points: Point1" in prompt
        assert "Language: ar" in prompt

class TestParseAiResponse:
    def test_valid_json_returns_dict(self):
        json_str = '{"subject": "Hi", "body": "Hello", "word_count": 3}'
        result = parse_ai_response(json_str)
        assert result["subject"] == "Hi"
    def test_json_with_markdown_code_block(self):
        input_text = '```json\n{"subject": "S", "body": "B", "word_count": 1}\n```'
        result = parse_ai_response(input_text)
        assert result["subject"] == "S"
    def test_json_with_plain_code_block(self):
        input_text = '```\n{"subject": "S", "body": "B", "word_count": 1}\n```'
        result = parse_ai_response(input_text)
        assert result["subject"] == "S"
    def test_missing_word_count_raises_value_error(self):
        json_str = '{"subject": "Hi", "body": "Hello"}'
        with pytest.raises(ValueError): parse_ai_response(json_str)
    def test_missing_subject_raises_value_error(self):
        json_str = '{"body": "Hello", "word_count": 1}'
        with pytest.raises(ValueError): parse_ai_response(json_str)
    def test_missing_body_raises_value_error(self):
        json_str = '{"subject": "Hi", "word_count": 1}'
        with pytest.raises(ValueError): parse_ai_response(json_str)
    def test_invalid_json_raises_value_error(self):
        with pytest.raises(ValueError): parse_ai_response("not json")
    def test_empty_string_raises_value_error(self):
        with pytest.raises(ValueError): parse_ai_response("")
    def test_json_with_extra_fields_still_valid(self):
        json_str = '{"subject": "S", "body": "B", "word_count": 1, "extra": "field"}'
        result = parse_ai_response(json_str)
        assert result["subject"] == "S"

class TestAIServiceInit:
    @patch.dict('os.environ', {'GROQ_API_KEY': 'test_key'})
    def test_initializes_with_api_key(self):
        service = AIService()
        assert service.client is not None
    @patch.dict('os.environ', clear=True)
    def test_raises_error_without_api_key(self):
        with pytest.raises(AIServiceError, match="GROQ_API_KEY not found"): AIService()
    @patch.dict('os.environ', {'GROQ_API_KEY': 'test_key'})
    def test_default_model_set(self):
        service = AIService()
        assert service.model is not None
    @patch.dict('os.environ', {'GROQ_API_KEY': 'test_key'})
    def test_custom_model_override(self):
        service = AIService(model="custom-model")
        assert service.model == "custom-model"
    @patch.dict('os.environ', {'GROQ_API_KEY': 'test_key'})
    def test_custom_temperature_override(self):
        service = AIService(temperature=0.7)
        assert service.temperature == 0.7
    @patch.dict('os.environ', {'GROQ_API_KEY': 'test_key'})
    def test_custom_max_tokens_override(self):
        service = AIService(max_tokens=500)
        assert service.max_tokens == 500
    @patch.dict('os.environ', {'GROQ_API_KEY': 'test_key'})
    def test_max_temperature_allowed(self):
        service = AIService(temperature=2.0)
        assert service.temperature == 2.0

class TestAIServiceGenerate:
    @patch.dict('os.environ', {'GROQ_API_KEY': 'test_key'})
    def test_empty_prompt_raises_error(self):
        service = AIService()
        with pytest.raises(AIServiceError, match="Prompt is required"): service.generate("")
    @patch.dict('os.environ', {'GROQ_API_KEY': 'test_key'})
    def test_none_prompt_raises_error(self):
        service = AIService()
        with pytest.raises(AIServiceError): service.generate(None)
    @patch.dict('os.environ', {'GROQ_API_KEY': 'test_key'})
    @patch('backend.services.ai_service.Groq')
    def test_generate_calls_api(self, mock_groq_class):
        mock_client = Mock()
        mock_completion = Mock()
        mock_completion.choices = [Mock()]
        mock_completion.choices[0].message.content = "Generated text"
        mock_client.chat.completions.create.return_value = mock_completion
        mock_groq_class.return_value = mock_client
        service = AIService()
        result = service.generate("Test prompt")
        assert result == "Generated text"
        mock_client.chat.completions.create.assert_called_once()
    @patch.dict('os.environ', {'GROQ_API_KEY': 'test_key'})
    @patch('backend.services.ai_service.Groq')
    def test_generate_uses_correct_parameters(self, mock_groq_class):
        mock_client = Mock()
        mock_completion = Mock()
        mock_completion.choices = [Mock()]
        mock_completion.choices[0].message.content = "Text"
        mock_client.chat.completions.create.return_value = mock_completion
        mock_groq_class.return_value = mock_client
        service = AIService(temperature=0.7, max_tokens=200)
        service.generate("Test")
        kwargs = mock_client.chat.completions.create.call_args.kwargs
        assert kwargs['model'] == service.model
        assert kwargs['temperature'] == 0.7
        assert kwargs['max_tokens'] == 200
        assert kwargs['top_p'] == 1
        assert kwargs['stream'] is False
    @patch.dict('os.environ', {'GROQ_API_KEY': 'test_key'})
    @patch('backend.services.ai_service.Groq')
    def test_generate_groq_error_raises_service_error(self, mock_groq_class):
        from groq import GroqError
        mock_client = Mock()
        mock_client.chat.completions.create.side_effect = GroqError("API error")
        mock_groq_class.return_value = mock_client
        service = AIService()
        with pytest.raises(AIServiceError, match="Groq API error"): service.generate("Test")
    @patch.dict('os.environ', {'GROQ_API_KEY': 'test_key'})
    @patch('backend.services.ai_service.Groq')
    def test_generate_general_exception_raises_service_error(self, mock_groq_class):
        mock_client = Mock()
        mock_client.chat.completions.create.side_effect = Exception("Unknown error")
        mock_groq_class.return_value = mock_client
        service = AIService()
        with pytest.raises(AIServiceError, match="Unexpected error"): service.generate("Test")
    @patch.dict('os.environ', {'GROQ_API_KEY': 'test_key'})
    @patch('backend.services.ai_service.Groq')
    def test_generate_returns_content(self, mock_groq_class):
        mock_client = Mock()
        mock_completion = Mock()
        mock_message = Mock()
        mock_message.content = "Generated response text"
        mock_completion.choices = [Mock()]
        mock_completion.choices[0].message = mock_message
        mock_client.chat.completions.create.return_value = mock_completion
        mock_groq_class.return_value = mock_client
        service = AIService()
        result = service.generate("Test prompt")
        assert result == "Generated response text"

class TestAIServiceGenerateSummary:
    @patch.dict('os.environ', {'GROQ_API_KEY': 'test_key'})
    def test_empty_text_raises_error(self):
        service = AIService()
        with pytest.raises(AIServiceError, match="Empty text"): service.generate_summary("")
    @patch.dict('os.environ', {'GROQ_API_KEY': 'test_key'})
    @patch('backend.services.ai_service.Groq')
    def test_generate_summary_calls_api(self, mock_groq_class):
        mock_client = Mock()
        mock_completion = Mock()
        mock_completion.choices = [Mock()]
        mock_completion.choices[0].message.content = "Summary"
        mock_client.chat.completions.create.return_value = mock_completion
        mock_groq_class.return_value = mock_client
        service = AIService()
        result = service.generate_summary("Long text here")
        assert result == "Summary"
        mock_client.chat.completions.create.assert_called_once()
    @patch.dict('os.environ', {'GROQ_API_KEY': 'test_key'})
    @patch('backend.services.ai_service.Groq')
    def test_generate_summary_with_custom_prompt(self, mock_groq_class):
        mock_client = Mock()
        mock_completion = Mock()
        mock_completion.choices = [Mock()]
        mock_completion.choices[0].message.content = "Summ"
        mock_client.chat.completions.create.return_value = mock_completion
        mock_groq_class.return_value = mock_client
        service = AIService()
        result = service.generate_summary("Text", prompt="Summarize this")
        assert result == "Summ"
        kwargs = mock_client.chat.completions.create.call_args.kwargs['messages'][0]['content']
        assert "Summarize this" in kwargs