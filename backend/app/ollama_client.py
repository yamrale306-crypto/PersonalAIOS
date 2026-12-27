"""Personal AI OS - Ollama Client for Local Model Inference"""

import asyncio
import json
from typing import Optional, Tuple


async def generate(model: str, prompt: str, temperature: float = 0.7) -> Tuple[Optional[str], str]:
    """
    Generate text using an Ollama local model.
    
    Returns:
        Tuple of (response_text, model_name)
        response_text is None if generation failed
    """
    import urllib.request
    import urllib.error
    
    url = f"http://localhost:11434/api/generate"
    
    payload = {
        "model": model,
        "prompt": prompt,
        "temperature": temperature,
        "stream": False,
    }
    
    try:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        
        with urllib.request.urlopen(req, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result.get("response", ""), model
    
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8") if e.fp else ""
        return None, f"Ollama HTTP error: {e.code}"
    except Exception as e:
        return None, f"Ollama connection error: {str(e)}"