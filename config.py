# config.py
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    TOKEN = os.getenv('DISCORD_TOKEN')
    VOICE_CHANNEL_ID = int(os.getenv('TARGET_VOICE_CHANNEL_ID', 0))
    TARGET_TIME = os.getenv('TARGET_TIME', '08:25')
    TIMEZONE = os.getenv('TIMEZONE', 'Asia/Jakarta')
    
    # LLM Config
    OLLAMA_URL = os.getenv('OLLAMA_URL', 'http://127.0.0.1:11434/api/generate')
    OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'mistral')
    BOT_CONTEXT = os.getenv('BOT_CONTEXT', 'Kamu adalah asisten rapat.')
    DEFAULT_MESSAGE = os.getenv('DEFAULT_MESSAGE', 'Halo.')

    @staticmethod
    def validate():
        if not Config.TOKEN or not Config.VOICE_CHANNEL_ID:
            raise ValueError("Token atau Channel ID belum diisi di .env")