# config.py
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    TOKEN = os.getenv('DISCORD_TOKEN')
    
    # Prioritas 1: ID
    VOICE_CHANNEL_ID = int(os.getenv('TARGET_VOICE_CHANNEL_ID', 0))
    
    # Prioritas 2: Nama
    GUILD_NAME = os.getenv('TARGET_GUILD_NAME', '')
    CHANNEL_NAME = os.getenv('TARGET_CHANNEL_NAME', '')

    TARGET_TIME = os.getenv('TARGET_TIME', '08:25')
    TIMEZONE = os.getenv('TIMEZONE', 'Asia/Jakarta')
    
    OLLAMA_URL = os.getenv('OLLAMA_URL', 'http://127.0.0.1:11434/api/generate')
    OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'mistral')
    BOT_CONTEXT = os.getenv('BOT_CONTEXT', 'Kamu adalah asisten rapat.')
    DEFAULT_MESSAGE = os.getenv('DEFAULT_MESSAGE', 'Halo.')

    @staticmethod
    def validate():
        if not Config.TOKEN:
            raise ValueError("Token belum diisi di .env")
        # Validasi minimal salah satu cara target (ID atau Nama) ada
        if not Config.VOICE_CHANNEL_ID and not (Config.GUILD_NAME and Config.CHANNEL_NAME):
             raise ValueError("Harus isi TARGET_VOICE_CHANNEL_ID atau (TARGET_GUILD_NAME & TARGET_CHANNEL_NAME) di .env")