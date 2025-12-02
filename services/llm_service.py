# services/llm_service.py

import requests
import json
import logging
from config import Config

logger = logging.getLogger(__name__)

def generate_response(prompt):
    """Mengirim prompt ke Ollama dan mendapatkan respons teks."""
    headers = {'Content-Type': 'application/json'}
    
    # Gabungkan context (system prompt) dengan input user
    full_prompt = f"System: {Config.BOT_CONTEXT}\nUser: {prompt}\nAssistant:"
    
    payload = {
        "model": Config.OLLAMA_MODEL,
        "prompt": full_prompt,
        "stream": False 
    }

    try:
        logger.info("Menghubungi Ollama...")
        response = requests.post(Config.OLLAMA_URL, headers=headers, data=json.dumps(payload))
        response.raise_for_status()
        
        result = response.json()
        text_response = result.get('response', '')
        logger.info(f"Ollama Response: {text_response[:50]}...") # Log sebagian saja
        return text_response
    except Exception as e:
        logger.error(f"Gagal koneksi ke Ollama: {e}")
        return Config.DEFAULT_MESSAGE