import os
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Configuration
EXA_API_KEY = os.getenv("EXA_API_KEY")
AZURE_API_KEY = os.getenv("AZURE_API_KEY")
AZURE_ENDPOINT = os.getenv("AZURE_ENDPOINT")
AZURE_API_VERSION = os.getenv("AZURE_API_VERSION", "2024-12-01-preview")

# ElevenLabs Configuration
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
ELEVENLABS_VOICE_SARAH = os.getenv("ELEVENLABS_VOICE_SARAH")
ELEVENLABS_VOICE_TONY = os.getenv("ELEVENLABS_VOICE_TONY")
ELEVENLABS_VOICE_BRIAN = os.getenv("ELEVENLABS_VOICE_BRIAN")

# API URLs
EXA_SEARCH_URL = "https://api.exa.ai/search"

# Request settings
REQUEST_TIMEOUT = 30
MAX_RETRIES = 3

# Output settings
OUTPUT_DIR = "output"

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def validate_config():
    """Validate that all required configuration is present"""
    required_vars = {
        'EXA_API_KEY': EXA_API_KEY,
        'AZURE_API_KEY': AZURE_API_KEY,
        'AZURE_ENDPOINT': AZURE_ENDPOINT,
    }
    
    missing = [var for var, value in required_vars.items() if not value]
    if missing:
        raise ValueError(f"Missing required environment variables: {', '.join(missing)}")
    
    return True

def validate_audio_config():
    """Validate that ElevenLabs configuration is present"""
    audio_vars = {
        'ELEVENLABS_API_KEY': ELEVENLABS_API_KEY,
        'ELEVENLABS_VOICE_SARAH': ELEVENLABS_VOICE_SARAH,
        'ELEVENLABS_VOICE_TONY': ELEVENLABS_VOICE_TONY,
        'ELEVENLABS_VOICE_BRIAN': ELEVENLABS_VOICE_BRIAN,
    }
    
    missing = [var for var, value in audio_vars.items() if not value]
    if missing:
        raise ValueError(f"Missing ElevenLabs configuration: {', '.join(missing)}")
    
    return True