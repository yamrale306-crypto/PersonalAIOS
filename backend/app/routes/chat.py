"""Personal AI OS - Chat Routes"""

from fastapi import APIRouter, Body, Depends, HTTPException, BackgroundTasks
from starlette import status
import json
import time

from app.config import settings, PRIMARY_MODEL, FALLBACK_MODEL, NVIDIA_BASE_URL, OLLAMA_BASE_URL
from app.database import fetch_one, fetch_all, execute
from app.database import create_tables

router = APIRouter(tags=["chat"])


@router.get("/")
async def list_models():
    """List available AI models."""
    import urllib.request
    
    # Check NVIDIA API availability
    nvidia_available = False
    if settings.nvidia_api_key:
        nvidia_available = True
    
    # Check Ollama availability
    ollama_available = False
    try:
        resp = urllib.request.urlopen(f"{OLLAMA_BASE_URL}/api/tags", timeout=2)
        ollama_available = resp.status == 200
    except Exception:
        pass
    
    models = []
    if nvidia_available:
        models.append({
            "id": PRIMARY_MODEL,
            "name": "Nemotron 3.5 Lightning 30B A3B",
            "type": "cloud",
            "provider": "nvidia"
        })
    if ollama_available:
        models.append({
            "id": FALLBACK_MODEL,
            "name": FALLBACK_MODEL,
            "type": "local",
            "provider": "ollama"
        })
    
    # Always include offline mode option
    models.append({
        "id": "offline",
        "name": "Offline Mode",
        "type": "offline",
        "provider": "local",
        "description": "AI features disabled, system functions only"
    })
    
    return {"models": models}


@router.post("/send")
async def send_message(
    message: str = Body(...),
    model: str = Body(default=PRIMARY_MODEL),
    conversation_id: str = Body(default="default")
):
    """Send a message to the AI model and get a response."""
    import asyncio
    
    start_time = time.time()
    
    # Determine which model to use
    use_cloud = model == PRIMARY_MODEL and settings.nvidia_api_key
    use_local = model == FALLBACK_MODEL or (not use_cloud and OLLAMA_BASE_URL)
    
    response_text = None
    model_used = model
    success = False
    error = None
    
    try:
        if use_cloud:
            # Call NVIDIA API
            import httpx
            headers = {
                "Authorization": f"Bearer {settings.nvidia_api_key}",
                "Content-Type": "application/json",
            }
            payload = {
                "model": model,
                "messages": [{"role": "user", "content": message}],
                "temperature": 0.7,
                "max_tokens": 1024,
            }
            try:
                async with httpx.AsyncClient(timeout=30) as client:
                    r = await client.post(
                        f"{NVIDIA_BASE_URL}/chat/completions",
                        headers=headers,
                        json=payload,
                    )
                    if r.status_code == 200:
                        result = r.json()
                        response_text = result["choices"][0]["message"]["content"]
                        success = True
                        model_used = PRIMARY_MODEL
                    else:
                        error = f"NVIDIA API error: {r.status_code}"
                        # Fall through to local
                        use_cloud = False
            except Exception as e:
                error = f"NVIDIA API connection error: {str(e)}"
                use_cloud = False
        
        if not use_cloud and use_local:
            # Call Ollama local model
            from app.ollama_client import generate
            response_text, model_used = await generate(
                model=model,
                prompt=message,
                temperature=0.7,
            )
            success = response_text is not None
            if not success:
                error = "Ollama model returned no response"
        
        if not use_cloud and not use_local:
            error = "No AI model available - cloud API missing and local not running"
            response_text = "I'm sorry, but I don't have access to an AI model right now. Please check the configuration."
    
    except Exception as e:
        error = f"Unexpected error: {str(e)}"
        response_text = "I encountered an error processing your request. Please try again."
        model_used = "error"
    
    duration = time.time() - start_time
    
    # Log the activity
    try:
        execute(
            """INSERT INTO activity_log 
               (task, agent, model, tool, target_device, start_time, duration, permission_state, result, verification_status) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                "ai_chat",
                "backend",
                model_used,
                "nvidia_api_or_ollama",
                None,
                start_time,
                duration,
                "approved",
                response_text or "",
                "verified" if success else "failed",
            ),
        )
    except Exception:
        pass  # Don't let logging break the main flow
    
    return {
        "response": response_text or "I'm sorry, I couldn't generate a response.",
        "model": model_used,
        "success": success,
        "duration": round(duration, 2),
        "error": error,
    }


@router.post("/switch-model")
async def switch_model(model_id: str = Body(...)):
    """Switch the active AI model."""
    valid_models = [PRIMARY_MODEL, FALLBACK_MODEL, "offline"]
    if model_id not in valid_models:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid model ID. Valid options: {valid_models}"
        )
    
    # Update model config in database
    execute(
        """INSERT INTO model_config (model_name, model_type) 
           VALUES (?, ?) 
           ON CONFLICT(model_name) 
           DO UPDATE SET last_used = CURRENT_TIMESTAMP""",
        (model_id, "cloud" if model_id == PRIMARY_MODEL else "local")
    )
    
    return {
        "active_model": model_id,
        "message": f"Model switched to {model_id}",
    }