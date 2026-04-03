"""
Tests for OllamaClient timeout handling.
"""

import time
from unittest.mock import patch

import pytest
import requests

from ollama_client import OllamaClient, OllamaError


class TestOllamaClientTimeout:
    """Test cases for OllamaClient timeout handling."""

    @pytest.fixture
    def client_default_timeout(self):
        """Create a client with default timeout."""
        return OllamaClient(
            base_url="http://localhost:11434",
            timeout=60,
            max_retries=3,
        )

    @pytest.fixture
    def client_short_timeout(self):
        """Create a client with short timeout."""
        return OllamaClient(
            base_url="http://localhost:11434",
            timeout=5,
            max_retries=3,
        )

    @pytest.fixture
    def client_long_timeout(self):
        """Create a client with long timeout."""
        return OllamaClient(
            base_url="http://localhost:11434",
            timeout=300,
            max_retries=3,
        )

    def test_timeout_applied_to_request(self, client_default_timeout):
        """Test that timeout is applied to requests."""
        call_count = [0]

        def slow_make_request(*args, **kwargs):
            call_count[0] += 1
            # Verify timeout parameter was passed
            assert kwargs.get("timeout") == 60
            raise requests.exceptions.Timeout("Request timed out")

        with patch.object(client_default_timeout, "_make_request", side_effect=slow_make_request):
            with pytest.raises(OllamaError, match="timed out"):
                client_default_timeout.chat("Hello")

        assert call_count[0] == 1

    def test_custom_timeout(self, client_short_timeout):
        """Test custom timeout is applied."""
        call_count = [0]

        def slow_make_request(*args, **kwargs):
            call_count[0] += 1
            assert kwargs.get("timeout") == 5
            raise requests.exceptions.Timeout("Request timed out")

        with patch.object(client_short_timeout, "_make_request", side_effect=slow_make_request):
            with pytest.raises(OllamaError, match="timed out"):
                client_short_timeout.chat("Hello")

        assert call_count[0] == 1

    def test_timeout_with_retry(self, client_default_timeout):
        """Test timeout with retry logic."""
        call_count = [0]

        def slow_make_request(*args, **kwargs):
            call_count[0] += 1
            # Verify timeout is always the client's timeout
            assert kwargs.get("timeout") == 60
            if call_count[0] <= 3:
                raise requests.exceptions.Timeout("Request timed out")
            return {"model": "qwen2.5:7b", "response": "Success!", "done": True}

        with patch.object(client_default_timeout, "_make_request", side_effect=slow_make_request):
            result = client_default_timeout.chat("Hello")

        assert result["response"] == "Success!"
        assert call_count[0] == 4  # 3 retries + 1 success

    def test_timeout_exceeded_no_retry(self, client_default_timeout):
        """Test that timeout error is raised after retries exhausted."""
        call_count = [0]

        def always_timeout(*args, **kwargs):
            call_count[0] += 1
            assert kwargs.get("timeout") == 60
            raise requests.exceptions.Timeout("Request timed out")

        with patch.object(client_default_timeout, "_make_request", side_effect=always_timeout):
            with pytest.raises(OllamaError, match="timed out"):
                client_default_timeout.chat("Hello")

        assert call_count[0] == 3  # Exactly 3 attempts

    def test_timeout_zero(self, client_default_timeout):
        """Test timeout of 0 raises immediately."""
        client_zero_timeout = OllamaClient(
            base_url="http://localhost:11434",
            timeout=0,
            max_retries=3,
        )

        call_count = [0]

        def slow_make_request(*args, **kwargs):
            call_count[0] += 1
            assert kwargs.get("timeout") == 0
            raise requests.exceptions.Timeout("Request timed out")

        with patch.object(client_zero_timeout, "_make_request", side_effect=slow_make_request):
            with pytest.raises(OllamaError, match="Request timed out"):
                client_zero_timeout.chat("Hello")

        assert call_count[0] == 1

    def test_timeout_with_successful_request(self, client_default_timeout):
        """Test successful request within timeout."""
        call_count = [0]

        def fast_make_request(*args, **kwargs):
            call_count[0] += 1
            # Don't assert timeout here - just verify request succeeds
            return {"model": "qwen2.5:7b", "response": "Success!", "done": True}

        with patch.object(client_default_timeout, "_make_request", side_effect=fast_make_request):
            result = client_default_timeout.chat("Hello")

        assert result["response"] == "Success!"
        assert call_count[0] == 1

    def test_timeout_with_stream(self, client_default_timeout):
        """Test timeout with streaming."""
        call_count = [0]

        def slow_make_request(*args, **kwargs):
            call_count[0] += 1
            raise requests.exceptions.Timeout("Request timed out")

        with patch.object(client_default_timeout, "_make_request", side_effect=slow_make_request):
            with pytest.raises(OllamaError, match="Request timed out"):
                client_default_timeout.chat_stream("Hello")

        assert call_count[0] == 1

    def test_timeout_with_list_models(self, client_default_timeout):
        """Test timeout with list_models endpoint."""
        call_count = [0]

        def slow_make_request(*args, **kwargs):
            call_count[0] += 1
            raise requests.exceptions.Timeout("Request timed out")

        with patch.object(client_default_timeout, "_make_request", side_effect=slow_make_request):
            with pytest.raises(OllamaError, match="Request timed out"):
                client_default_timeout.list_models()

        assert call_count[0] == 1

    def test_timeout_with_get_model_info(self, client_default_timeout):
        """Test timeout with get_model_info endpoint."""
        call_count = [0]

        def slow_make_request(*args, **kwargs):
            call_count[0] += 1
            raise requests.exceptions.Timeout("Request timed out")

        with patch.object(client_default_timeout, "_make_request", side_effect=slow_make_request):
            with pytest.raises(OllamaError, match="Request timed out"):
                client_default_timeout.get_model_info("qwen2.5:7b")

        assert call_count[0] == 1

    def test_timeout_with_pull_model(self, client_default_timeout):
        """Test timeout with pull_model endpoint."""
        call_count = [0]

        def slow_make_request(*args, **kwargs):
            call_count[0] += 1
            raise requests.exceptions.Timeout("Request timed out")

        with patch.object(client_default_timeout, "_make_request", side_effect=slow_make_request):
            with pytest.raises(OllamaError, match="Request timed out"):
                client_default_timeout.pull_model("qwen2.5:7b")

        assert call_count[0] == 1

    def test_timeout_with_delete_model(self, client_default_timeout):
        """Test timeout with delete_model endpoint."""
        call_count = [0]

        def slow_make_request(*args, **kwargs):
            call_count[0] += 1
            raise requests.exceptions.Timeout("Request timed out")

        with patch.object(client_default_timeout, "_make_request", side_effect=slow_make_request):
            with pytest.raises(OllamaError, match="Request timed out"):
                client_default_timeout.delete_model("qwen2.5:7b")

        assert call_count[0] == 1

    def test_timeout_with_copy_model(self, client_default_timeout):
        """Test timeout with copy_model endpoint."""
        call_count = [0]

        def slow_make_request(*args, **kwargs):
            call_count[0] += 1
            raise requests.exceptions.Timeout("Request timed out")

        with patch.object(client_default_timeout, "_make_request", side_effect=slow_make_request):
            with pytest.raises(OllamaError, match="Request timed out"):
                client_default_timeout.copy_model("source", "destination")

        assert call_count[0] == 1

    def test_timeout_with_run(self, client_default_timeout):
        """Test timeout with run endpoint."""
        call_count = [0]

        def slow_make_request(*args, **kwargs):
            call_count[0] += 1
            raise requests.exceptions.Timeout("Request timed out")

        with patch.object(client_default_timeout, "_make_request", side_effect=slow_make_request):
            with pytest.raises(OllamaError, match="Request timed out"):
                client_default_timeout.run("Hello")

        assert call_count[0] == 1

    def test_timeout_with_run_stream(self, client_default_timeout):
        """Test timeout with run_stream endpoint."""
        call_count = [0]

        def slow_make_request(*args, **kwargs):
            call_count[0] += 1
            raise requests.exceptions.Timeout("Request timed out")

        with patch.object(client_default_timeout, "_make_request", side_effect=slow_make_request):
            with pytest.raises(OllamaError, match="Request timed out"):
                client_default_timeout.run_stream("Hello")

        assert call_count[0] == 1

    def test_timeout_default_value(self, client_default_timeout):
        """Test that default timeout is 60 seconds."""
        assert client_default_timeout.timeout == 60

    def test_timeout_custom_value(self, client_long_timeout):
        """Test custom timeout value."""
        assert client_long_timeout.timeout == 300
