import os
from dotenv import load_dotenv

# Load variables from .env file
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@localhost:3306/complaint_db")
SECRET_KEY = os.getenv("SECRET_KEY", "9a7c3e5d8b6f2a1c4e8d0f3b7a5e9d2c1b0a7f4e8c3d6f1a9b2c5d8e0f3a7c6b")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
