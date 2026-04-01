import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '..', '..', '..', '.env'))


class Config:
    REDIS_URL: str = os.getenv('REDIS_URL', 'redis://localhost:6379')
    INTERNAL_API_URL: str = os.getenv('INTERNAL_API_URL', 'http://localhost:4000')
    INTERNAL_API_SECRET: str = os.getenv('INTERNAL_API_SECRET', '')
    R2_ENDPOINT: str = os.getenv('R2_ENDPOINT', '')
    R2_ACCESS_KEY_ID: str = os.getenv('R2_ACCESS_KEY_ID', '')
    R2_SECRET_ACCESS_KEY: str = os.getenv('R2_SECRET_ACCESS_KEY', '')
    R2_BUCKET_NAME: str = os.getenv('R2_BUCKET_NAME', 'interiorscience')
    MODEL_DIR: str = os.getenv('MODEL_DIR', os.path.join(os.path.dirname(__file__), '..', 'models'))


config = Config()
