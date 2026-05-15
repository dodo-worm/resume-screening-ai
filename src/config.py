"""
Configuration settings for the PDF RAG Chatbot.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Model configuration
GEMINI_MODEL = "gemini-1.5-pro"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Chunking configuration
DEFAULT_CHUNK_SIZE = 1000
DEFAULT_CHUNK_OVERLAP = 200
MIN_CHUNK_SIZE = 100
MAX_CHUNK_SIZE = 2000

# Retrieval configuration
DEFAULT_TOP_K = 5
MIN_TOP_K = 1
MAX_TOP_K = 20

# Similarity thresholds
SIMILARITY_THRESHOLD = 0.5
HIGH_SIMILARITY_THRESHOLD = 0.7

# Vector store configuration
FAISS_INDEX_TYPE = "IP"  # Inner Product for normalized embeddings

# Session configuration
MAX_CHAT_HISTORY = 50
SESSION_TIMEOUT_MINUTES = 60

# Analytics configuration
RESPONSE_TIME_SLOW_THRESHOLD = 10.0  # seconds

# File limits
MAX_FILE_SIZE_MB = 50
MAX_PDF_PAGES = 500

# Supported formats
SUPPORTED_EXTENSIONS = {".pdf"}

# Application metadata
APP_TITLE = "Multi-Document PDF RAG Chatbot"
APP_VERSION = "1.0.0"

# Paths
ASSETS_PATH = Path("assets")
CACHE_PATH = Path(".cache")

# Logging
LOG_FILE = "app.log"
LOG_LEVEL = "INFO"