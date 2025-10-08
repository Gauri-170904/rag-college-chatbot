# Configuration settings for the RAG chatbot
import os

# Model settings
EMBEDDING_MODEL = "all-MiniLM-L6-v2"  # Lightweight embedding model
CHAT_MODEL = "microsoft/DialoGPT-medium"  # Conversational model

# Paths
DATA_DIR = "data"
PDF_PATH = os.path.join(DATA_DIR, "college_info.pdf")
CHUNK_SIZE = 500  # Characters per text chunk
CHUNK_OVERLAP = 50  # Overlap between chunks

# Speech settings
RATE = 180  # Words per minute for TTS
VOLUME = 0.9  # Volume level (0.0 to 1.0)

# Navigation settings
NAVIGATION_KEYWORDS = [
    "take me to", "go to", "navigate to", "show me", 
    "direct me to", "lead me to", "find room", "room number", "where is"
]