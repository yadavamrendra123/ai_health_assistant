import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    # Application Settings
    APP_NAME = os.getenv('APP_NAME', 'AI Health Assistant')
    APP_VERSION = os.getenv('APP_VERSION', '1.0.0')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'

    # Model Configuration
    MODEL_NAME = os.getenv('MODEL_NAME', 'microsoft/BioGPT-large')
    MAX_NEW_TOKENS = int(os.getenv('MAX_NEW_TOKENS', 512))
    TEMPERATURE = float(os.getenv('TEMPERATURE', 0.7))

    # Knowledge Base
    KB_PATH = os.getenv('KB_PATH', 'data/medical_kb.txt')

    # Security
    SECRET_KEY = os.getenv('SECRET_KEY', 'default-secret-key-change-in-production')
    SESSION_TIMEOUT = int(os.getenv('SESSION_TIMEOUT', 3600))

    # Database
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///health_assistant.db')

    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'logs/app.log')

    # File Upload
    MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE', 10485760))  # 10MB
    ALLOWED_EXTENSIONS = os.getenv('ALLOWED_EXTENSIONS', 'pdf,docx,txt,md').split(',')

    # Authentication
    AUTH_ENABLED = os.getenv('AUTH_ENABLED', 'true').lower() == 'true'
    ADMIN_USERNAME = os.getenv('ADMIN_USERNAME', 'admin')
    ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'hashed_password_here')

    @classmethod
    def validate_config(cls):
        """Validate critical configuration values"""
        if not cls.SECRET_KEY or cls.SECRET_KEY == 'default-secret-key-change-in-production':
            raise ValueError("SECRET_KEY must be set in environment variables")

        if not os.path.exists(cls.KB_PATH):
            raise FileNotFoundError(f"Knowledge base file not found: {cls.KB_PATH}")

        # Ensure logs directory exists
        log_dir = os.path.dirname(cls.LOG_FILE)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)