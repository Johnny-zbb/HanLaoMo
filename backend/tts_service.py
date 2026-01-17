import edge_tts
import uuid
import os

AUDIO_DIR = "audio_cache"
os.makedirs(AUDIO_DIR, exist_ok=True)

# Voice suitable for Han Li (Calm, Male Chinese)
VOICE = "zh-CN-YunxiNeural" 

async def generate_audio(text: str) -> str:
    """
    Generates TTS audio for the given text and returns the file path.
    """
    filename = f"{uuid.uuid4()}.mp3"
    file_path = os.path.join(AUDIO_DIR, filename)
    
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(file_path)
    
    return file_path
