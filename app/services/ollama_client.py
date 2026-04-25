"""
Ollama Client Service
Handles communication with the Ollama API for local LLM inference.
"""

import requests
import json
import os
from typing import Generator, Optional, List, Dict


class OllamaClient:
    """Client for interacting with Ollama API."""

    def __init__(self, base_url: str = None, model: str = None):
        """Initialize the Ollama client."""
        self.base_url = base_url or os.environ.get('OLLAMA_BASE_URL', 'http://localhost:11434')
        self.model = model or os.environ.get('OLLAMA_MODEL', 'llama3.2:3b')

    def is_available(self) -> bool:
        """Check if Ollama server is available."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except requests.RequestException:
            return False

    def list_models(self) -> List[Dict]:
        """List available models in Ollama."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
            if response.status_code == 200:
                data = response.json()
                return data.get('models', [])
        except requests.RequestException:
            pass
        return []

    def generate(self, prompt: str, system_prompt: str = None,
                 conversation_history: List[Dict] = None,
                 stream: bool = True) -> Generator[str, None, None]:
        """
        Generate a response from the LLM.

        Args:
            prompt: The user's message
            system_prompt: The system prompt for the AI
            conversation_history: List of previous messages [{'role': 'user/assistant', 'content': '...'}]
            stream: Whether to stream the response

        Yields:
            Chunks of the generated response
        """
        # Build messages list
        messages = []

        # Add system prompt
        if system_prompt:
            messages.append({
                'role': 'system',
                'content': system_prompt
            })

        # Add conversation history
        if conversation_history:
            for msg in conversation_history:
                messages.append({
                    'role': msg.get('role', 'user'),
                    'content': msg.get('content', '')
                })

        # Add current prompt
        messages.append({
            'role': 'user',
            'content': prompt
        })

        # Prepare request
        payload = {
            'model': self.model,
            'messages': messages,
            'stream': stream
        }

        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                stream=stream,
                timeout=120
            )

            if response.status_code != 200:
                yield f"Error: Ollama returned status {response.status_code}"
                return

            if stream:
                for line in response.iter_lines():
                    if line:
                        try:
                            data = json.loads(line)
                            if 'message' in data:
                                content = data['message'].get('content', '')
                                if content:
                                    yield content
                        except json.JSONDecodeError:
                            continue
            else:
                data = response.json()
                if 'message' in data:
                    yield data['message'].get('content', '')

        except requests.RequestException as e:
            yield f"Error: Could not connect to Ollama - {str(e)}"

    def generate_with_context(self, prompt: str, context: str,
                              system_prompt: str = None) -> Generator[str, None, None]:
        """
        Generate a response with additional context.

        Args:
            prompt: The user's message
            context: Additional context to include
            system_prompt: The system prompt for the AI

        Yields:
            Chunks of the generated response
        """
        full_prompt = f"Context: {context}\n\nQuestion: {prompt}"
        yield from self.generate(full_prompt, system_prompt=system_prompt)