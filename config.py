import os
from dotenv import load_dotenv
load_dotenv()
BASE=os.path.dirname(os.path.abspath(__file__))
class Config:
    DATABASE=os.path.join(BASE,"feedback.db")
    UPLOADS=os.path.join(BASE,"uploads")
    MAX_CONTENT_LENGTH=1024*1024
    API_KEY=os.getenv("GEMINI_API_KEY","")
    MODEL=os.getenv("GEMINI_MODEL","gemini-3.8-flash")
