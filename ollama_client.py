"""
OllamaClient module for interacting with the Ollama API.
"""

import json
import time
from typing import Any, Dict, Optional, List, Union


class OllamaError(Exception):
    """Exception raised for Ollama API errors."""
    pass


class OllamaClient:
    """Client class for interacting with the Ollama API."""

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        timeout: int = 60,
        max_retries: int = 3,
        model: Optional[str] = None,
    ):
        """
        Initialize OllamaClient.

        Args:
            base_url: Base URL for the Ollama API (default: http://localhost:11434)
            timeout: Request timeout in seconds (default: 60)
            max_retries: Maximum number of retries on network errors (default: 3)
            model: Default model to use (optional)
        """
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.model = model
        self._session: Optional[Any] = None

    def _get_session(self) -> Any:
        """Get or create HTTP session."""
        if self._session is None:
            import requests
            self._session = requests.Session()
        return self._session

    def _make_request(
        self,
        endpoint: str,
        method: str = "POST",
        json_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Make an HTTP request with retry logic.

        Args:
            endpoint: API endpoint path
            method: HTTP method (default: POST)
            json_data: JSON data to send (default: None)

        Returns:
            Response JSON

        Raises:
            OllamaError: On API error or after max retries
        """
        url = f"{self.base_url}{endpoint}"
        headers = {"Content-Type": "application/json"}

        for attempt in range(self.max_retries):
            try:
                response = self._get_session().request(
                    method,
                    url,
                    json=json_data,
                    timeout=self.timeout,
                    headers=headers,
                )
                response.raise_for_status()
                return response.json()

            except requests.exceptions.Timeout:
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    time.sleep(wait_time)
                    continue
                raise OllamaError(f"Request timed out after {self.timeout}s")

            except requests.exceptions.ConnectionError:
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt
                    time.sleep(wait_time)
                    continue
                raise OllamaError("Failed to connect to Ollama service")

            except requests.exceptions.HTTPError as http_err:
                if response.status_code == 500:
                    # Server error - retry
                    if attempt < self.max_retries - 1:
                        wait_time = 2 ** attempt
                        time.sleep(wait_time)
                        continue
                    raise OllamaError(f"Server error: {response.text}")
                raise OllamaError(f"HTTP {response.status_code}: {response.text}")

            except requests.exceptions.RequestException as req_err:
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt
                    time.sleep(wait_time)
                    continue
                raise OllamaError(f"Request failed: {req_err}")

        raise OllamaError("Max retries exceeded")

    def _validate_json_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate that response contains valid JSON structure.

        Args:
            response: Raw response dictionary

        Returns:
            Validated response dictionary

        Raises:
            OllamaError: If response is not valid JSON
        """
        if not isinstance(response, dict):
            raise OllamaError("Response is not a valid JSON object")

        # Check for expected fields based on endpoint
        if "error" in response:
            raise OllamaError(response["error"])

        return response

    def chat(
        self,
        prompt: str,
        system: Optional[str] = None,
        context: Optional[List[int]] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        top_k: Optional[int] = None,
        num_predict: Optional[int] = None,
        stream: bool = False,
    ) -> Dict[str, Any]:
        """
        Send a prompt and get a chat response.

        Args:
            prompt: The user prompt
            system: System prompt (optional)
            context: Previous message context (optional)
            temperature: Sampling temperature (optional)
            top_p: Nucleus sampling parameter (optional)
            top_k: Top-k sampling parameter (optional)
            num_predict: Max tokens to predict (optional)
            stream: Whether to stream response (default: False)

        Returns:
            Response dictionary with message content

        Raises:
            OllamaError: On API error
        """
        # Build request payload
        payload: Dict[str, Any] = {
            "model": self.model or "",
            "prompt": prompt,
            "stream": stream,
        }

        if system:
            payload["system"] = system
        if context is not None:
            payload["context"] = context
        if temperature is not None:
            payload["temperature"] = temperature
        if top_p is not None:
            payload["top_p"] = top_p
        if top_k is not None:
            payload["top_k"] = top_k
        if num_predict is not None:
            payload["num_predict"] = num_predict

        # Make request
        response = self._make_request("/api/generate", json_data=payload)

        # Validate response
        validated_response = self._validate_json_response(response)

        return validated_response

    def chat_stream(
        self,
        prompt: str,
        system: Optional[str] = None,
        context: Optional[List[int]] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        top_k: Optional[int] = None,
        num_predict: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """
        Send a prompt and stream chat responses.

        Args:
            prompt: The user prompt
            system: System prompt (optional)
            context: Previous message context (optional)
            temperature: Sampling temperature (optional)
            top_p: Nucleus sampling parameter (optional)
            top_k: Top-k sampling parameter (optional)
            num_predict: Max tokens to predict (optional)

        Returns:
            List of response chunks

        Raises:
            OllamaError: On API error
        """
        payload: Dict[str, Any] = {
            "model": self.model or "",
            "prompt": prompt,
            "stream": True,
        }

        if system:
            payload["system"] = system
        if context is not None:
            payload["context"] = context
        if temperature is not None:
            payload["temperature"] = temperature
        if top_p is not None:
            payload["top_p"] = top_p
        if top_k is not None:
            payload["top_k"] = top_k
        if num_predict is not None:
            payload["num_predict"] = num_predict

        # Make request using _make_request for retry/timeout handling
        response = self._make_request("/api/generate", json_data=payload)

        # Stream responses
        chunks: List[Dict[str, Any]] = []
        for line in response.get("response", "").splitlines():
            if line:
                chunk = json.loads(line)
                chunks.append(chunk)

        return chunks

    def list_models(self) -> List[Dict[str, Any]]:
        """
        List available models.

        Returns:
            List of available models

        Raises:
            OllamaError: On API error
        """
        response = self._make_request("/api/tags")
        return response.get("models", [])

    def get_model_info(self, model_name: str) -> Dict[str, Any]:
        """
        Get information about a specific model.

        Args:
            model_name: Name of the model

        Returns:
            Model information dictionary

        Raises:
            OllamaError: On API error
        """
        response = self._make_request(f"/api/show?name={model_name}")
        return response

    def pull_model(self, model_name: str, progress_callback: Optional[callable] = None) -> None:
        """
        Pull a model from the library.

        Args:
            model_name: Name of the model to pull
            progress_callback: Optional callback for progress updates

        Raises:
            OllamaError: On API error
        """
        payload = {"name": model_name}
        if progress_callback:
            payload["stream"] = True

        response = self._make_request("/api/pull", json_data=payload)

        if progress_callback:
            status = response.get("status", "")
            total = response.get("total", 0)
            completed = response.get("completed", 0)
            digest = response.get("digest", "")
            progress_callback(digest, completed, total, status)

    def delete_model(self, model_name: str) -> Dict[str, Any]:
        """
        Delete a model.

        Args:
            model_name: Name of the model to delete

        Returns:
            Deletion response

        Raises:
            OllamaError: On API error
        """
        response = self._make_request(f"/api/delete?name={model_name}")
        return response

    def copy_model(self, source: str, destination: str) -> Dict[str, Any]:
        """
        Copy a model to a new name.

        Args:
            source: Source model name
            destination: Destination model name

        Returns:
            Copy response

        Raises:
            OllamaError: On API error
        """
        payload = {"source": source, "destination": destination}
        response = self._make_request("/api/copy", json_data=payload)
        return response

    def run(self, prompt: str, system: Optional[str] = None) -> str:
        """
        Run a prompt and return the response text.

        Args:
            prompt: The user prompt
            system: System prompt (optional)

        Returns:
            Response text

        Raises:
            OllamaError: On API error
        """
        response = self.chat(prompt, system=system)
        return response.get("response", "")

    def run_stream(self, prompt: str, system: Optional[str] = None) -> str:
        """
        Run a prompt with streaming and return the full response text.

        Args:
            prompt: The user prompt
            system: System prompt (optional)

        Returns:
            Full response text

        Raises:
            OllamaError: On API error
        """
        chunks = self.chat_stream(prompt, system=system)
        return "".join(chunk.get("response", "") for chunk in chunks)

    def close(self) -> None:
        """Close the HTTP session."""
        if self._session is not None:
            self._session.close()
            self._session = None
