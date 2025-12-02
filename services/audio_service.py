# services/audio_service.py
from gtts import gTTS
import os
import logging

logger = logging.getLogger(__name__)

def text_to_speech(text, filename="response.mp3"):
    """Mengubah teks menjadi file audio MP3."""
    try:
        # Lang='id' untuk aksen Indonesia
        tts = gTTS(text=text, lang='id')
        tts.save(filename)
        logger.info(f"Audio berhasil digenerate: {filename}")
        return filename
    except Exception as e:
        logger.error(f"Gagal convert text to speech: {e}")
        return None