"""
Tests for OllamaClient retry logic.
"""

import time
from unittest.mock import patch

import pytest
import requests

from ollama_client import OllamaClient, OllamaError


class TestOllamaClientRetry:
    """Test cases for OllamaClient retry logic."""

    @pytest.fixture
    def client_with_retries(self):
        """Create a client with retry configuration."""
        return OllamaClient(
            base_url="http://localhost:11434",
            timeout=60,
            max_retries=3,
        )

    @pytest.fixture
    def client_no_retries(self):
        """Create a client without retries."""
        return OllamaClient(
            base_url="http://localhost:11434",
            timeout=60,
            max_retries=0,
        )

    def test_retry_on_timeout(self, client_with_retries):
        """Test retry on timeout errors."""
        call_count = [0]

        def failing_make_request(*args, **kwargs):
            call_count[0] += 1
            if call_count[0] <= 3:
                raise requests.exceptions.Timeout("Request timed out")
            return {"model": "qwen2.5:7b", "response": "Success!", "done": True}

        with patch.object(client_with_retries, "_make_request", side_effect=failing_make_request):
            result = client_with_retries.chat("Hello")

        assert result["response"] == "Success!"
        assert call_count[0] == 4  # 3 retries + 1 success

    def test_retry_on_connection_error(self, client_with_retries):
        """Test retry on connection errors."""
        call_count = [0]

        def failing_make_request(*args, **kwargs):
            call_count[0] += 1
            if call_count[0] <= 3:
                raise requests.exceptions.ConnectionError("Connection failed")
            return {"model": "qwen2.5:7b", "response": "Success!", "done": True}

        with patch.object(client_with_retries, "_make_request", side_effect=failing_make_request):
            result = client_with_retries.chat("Hello")

        assert result["response"] == "Success!"
        assert call_count[0] == 4  # 3 retries + 1 success

    def test_retry_on_server_error(self, client_with_retries):
        """Test retry on 500 server errors."""
        call_count = [0]

        def failing_make_request(*args, **kwargs):
            call_count[0] += 1
            if call_count[0] <= 3:
                # Simulate HTTP 500 error
                response = requests.Response()
                response.status_code = 500
                response._content = b'{"error": "Internal server error"}'
                response.raise_for_status()
            return {"model": "qwen2.5:7b", "response": "Success!", "done": True}

        with patch.object(client_with_retries, "_make_request", side_effect=failing_make_request):
            result = client_with_retries.chat("Hello")

        assert result["response"] == "Success!"
        assert call_count[0] == 4  # 3 retries + 1 success

    def test_no_retry_on_timeout(self, client_no_retries):
        """Test no retry when max_retries is 0."""
        call_count = [0]

        def always_timeout(*args, **kwargs):
            call_count[0] += 1
            raise requests.exceptions.Timeout("Request timed out")

        with patch.object(client_no_retries, "_make_request", side_effect=always_timeout):
            with pytest.raises(OllamaError, match="Request timed out"):
                client_no_retries.chat("Hello")

        assert call_count[0] == 1

    def test_no_retry_on_connection_error(self, client_no_retries):
        """Test no retry when max_retries is 0."""
        call_count = [0]

        def always_connection_error(*args, **kwargs):
            call_count[0] += 1
            raise requests.exceptions.ConnectionError("Connection failed")

        with patch.object(client_no_retries, "_make_request", side_effect=always_connection_error):
            with pytest.raises(OllamaError, match="Failed to connect"):
                client_no_retries.chat("Hello")

        assert call_count[0] == 1

    def test_exponential_backoff(self, client_with_retries):
        """Test exponential backoff between retries."""
        call_times = []

        def failing_make_request(*args, **kwargs):
            call_times.append(time.time())
            if len(call_times) <= 3:
                raise requests.exceptions.Timeout("Request timed out")
            return {"model": "qwen2.5:7b", "response": "Success!", "done": True}

        with patch.object(client_with_retries, "_make_request", side_effect=failing_make_request):
            result = client_with_retries.chat("Hello")

        assert result["response"] == "Success!"
        assert len(call_times) == 4

        # Check exponential backoff: intervals should be 1, 2, 4 seconds
        intervals = [call_times[i + 1] - call_times[i] for i in range(len(call_times) - 1)]
        # Allow some tolerance for timing
        assert intervals[0] >= 1  # First retry after 1 second
        assert intervals[1] >= 2  # Second retry after 2 seconds
        assert intervals[2] >= 4  # Third retry after 4 seconds

    def test_retry_on_rate_limit(self, client_with_retries):
        """Test retry on 429 rate limit errors."""
        call_count = [0]

        def failing_make_request(*args, **kwargs):
            call_count[0] += 1
            if call_count[0] <= 3:
                # Simulate HTTP 429 rate limit
                response = requests.Response()
                response.status_code = 429
                response._content = b'{"error": "Rate limit exceeded"}'
                response.raise_for_status()
            return {"model": "qwen2.5:7b", "response": "Success!", "done": True}

        with patch.object(client_with_retries, "_make_request", side_effect=failing_make_request):
            result = client_with_retries.chat("Hello")

        assert result["response"] == "Success!"
        assert call_count[0] == 4  # 3 retries + 1 success

    def test_max_retries_exceeded(self, client_with_retries):
        """Test that OllamaError is raised after max retries exceeded."""
        call_count = [0]

        def always_failing_make_request(*args, **kwargs):
            call_count[0] += 1
            raise requests.exceptions.Timeout("Request timed out")

        with patch.object(client_with_retries, "_make_request", side_effect=always_failing_make_request):
            with pytest.raises(OllamaError, match="Max retries exceeded"):
                client_with_retries.chat("Hello")

        assert call_count[0] == 3  # Exactly 3 attempts

    def test_retry_with_custom_backoff(self, client_with_retries):
        """Test that backoff is exponential (2^attempt)."""
        call_times = []

        def failing_make_request(*args, **kwargs):
            call_times.append(time.time())
            if len(call_times) <= 3:
                raise requests.exceptions.Timeout("Request timed out")
            return {"model": "qwen2.5:7b", "response": "Success!", "done": True}

        with patch.object(client_with_retries, "_make_request", side_effect=failing_make_request):
            result = client_with_retries.chat("Hello")

        assert result["response"] == "Success!"

        # Verify exponential backoff pattern
        # Expected intervals: 1, 2, 4 seconds
        intervals = [call_times[i + 1] - call_times[i] for i in range(len(call_times) - 1)]
        assert intervals[0] >= 1
        assert intervals[1] >= 2
        assert intervals[2] >= 4
