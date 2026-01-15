# model_client.py
# Robust Ollama client for POST /api/generate (local Ollama server at port 11434)
import requests
from typing import Dict, Any

DEFAULT_OLLAMA_URL = "http://localhost:11434/api/generate"

def generate_with_ollama(prompt: str,
                        model: str = "llama3",
                        max_tokens: int = 512,
                        temperature: float = 0.2,
                        stream: bool = False,
                        ollama_url: str = DEFAULT_OLLAMA_URL) -> Dict[str, Any]:
    """
    Send prompt to Ollama /api/generate and return parsed response.
    Handles both 'response' and 'message'/'content' shapes found in different ollama versions.
    Returns dict with keys: success (bool), text (str), raw (dict)
    """
    payload = {
        "model": model,
        "prompt": prompt,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "stream": stream
    }

    try:
        r = requests.post(ollama_url, json=payload, timeout=60)
        r.raise_for_status()
    except Exception as e:
        return {"success": False, "text": f"Request to Ollama failed: {e}", "raw": None}

    try:
        data = r.json()
    except ValueError:
        return {"success": False, "text": "Invalid JSON returned by Ollama", "raw": r.text}

    # Debugging assistance: some versions return 'response', others return 'message': {'content':...}
    # Try common fields in order:
    text = None
    if isinstance(data, dict):
        if "response" in data and isinstance(data["response"], str):
            text = data["response"]
        elif "message" in data and isinstance(data["message"], dict) and "content" in data["message"]:
            text = data["message"]["content"]
        # some versions might return results list or generated_text:
        elif "generated_text" in data:
            text = data["generated_text"]
        elif "results" in data and isinstance(data["results"], list) and len(data["results"])>0:
            # try common subkeys
            first = data["results"][0]
            if isinstance(first, dict):
                text = first.get("text") or first.get("content") or None

    if text is None:
        # fallback: stringify data
        return {"success": False, "text": "Unable to parse Ollama response", "raw": data}

    return {"success": True, "text": text, "raw": data}
