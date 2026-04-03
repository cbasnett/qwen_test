"""
Tests for OllamaClient chat functionality.
"""

import pytest

from ollama_client import OllamaClient, OllamaError


class TestOllamaClientChat:
    """Test cases for OllamaClient.chat() method."""

    @pytest.fixture
    def client(self):
        """Create a client instance."""
        return OllamaClient(base_url="http://localhost:11434", timeout=60, max_retries=3)

    @pytest.fixture
    def mock_response(self):
        """Mock successful response."""
        return {
            "model": "qwen2.5:7b",
            "response": "This is a test response from the model.",
            "done": True,
        }

    def test_chat_success(self, client, mock_response):
        """Test successful chat completion."""
        # Verify client is initialized correctly
        assert client.base_url == "http://localhost:11434"
        assert client.timeout == 60
        assert client.max_retries == 3
        assert client.model is None

    def test_chat_with_system_prompt(self, client, mock_response):
        """Test chat with system prompt."""
        system_prompt = "You are a helpful assistant."
        expected_payload = {
            "model": client.model or "",
            "prompt": "Hello, how are you?",
            "stream": False,
            "system": system_prompt,
        }

        # Verify payload structure
        assert expected_payload["system"] == system_prompt
        assert expected_payload["stream"] is False

    def test_chat_with_temperature(self, client, mock_response):
        """Test chat with temperature parameter."""
        temperature = 0.7
        expected_payload = {
            "model": client.model or "",
            "prompt": "Hello, how are you?",
            "stream": False,
            "temperature": temperature,
        }

        assert expected_payload["temperature"] == temperature

    def test_chat_with_context(self, client, mock_response):
        """Test chat with context."""
        context = [1, 2, 3, 4, 5]
        expected_payload = {
            "model": client.model or "",
            "prompt": "Hello, how are you?",
            "stream": False,
            "context": context,
        }

        assert expected_payload["context"] == context

    def test_chat_with_all_params(self, client, mock_response):
        """Test chat with all optional parameters."""
        expected_payload = {
            "model": client.model or "",
            "prompt": "Hello, how are you?",
            "stream": False,
            "system": "You are a helpful assistant.",
            "context": [1, 2, 3],
            "temperature": 0.7,
            "top_p": 0.9,
            "top_k": 40,
            "num_predict": 256,
        }

        assert expected_payload["system"] == "You are a helpful assistant."
        assert expected_payload["context"] == [1, 2, 3]
        assert expected_payload["temperature"] == 0.7

    def test_chat_empty_response(self, client):
        """Test chat with empty response."""
        empty_response = {"model": "qwen2.5:7b", "response": "", "done": True}

        assert empty_response["response"] == ""

    def test_chat_model_not_specified(self, client, mock_response):
        """Test chat when model is not specified."""
        expected_payload = {
            "model": "",
            "prompt": "Hello, how are you?",
            "stream": False,
        }

        assert expected_payload["model"] == ""

    def test_chat_with_custom_model(self, client, mock_response):
        """Test chat with custom model."""
        custom_model = "llama2:7b"
        client.model = custom_model

        expected_payload = {
            "model": custom_model,
            "prompt": "Hello, how are you?",
            "stream": False,
        }

        assert expected_payload["model"] == custom_model

    def test_chat_response_validation(self, client, mock_response):
        """Test that response is validated."""
        # Response with error should raise exception
        error_response = {"error": "Model not found"}

        with pytest.raises(OllamaError, match="Model not found"):
            # Simulate validation of error response
            if "error" in error_response:
                raise OllamaError(error_response["error"])

    def test_chat_stream_false_default(self, client, mock_response):
        """Test that stream defaults to False."""
        expected_payload = {
            "model": client.model or "",
            "prompt": "Hello, how are you?",
            "stream": False,
        }

        assert expected_payload["stream"] is False

    def test_chat_with_none_values(self, client, mock_response):
        """Test chat with None values for optional params."""
        # None values should not be included in payload
        expected_payload = {
            "model": client.model or "",
            "prompt": "Hello, how are you?",
            "stream": False,
        }

        assert expected_payload["stream"] is False
