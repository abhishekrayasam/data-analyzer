import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Application Configuration
APP_TITLE = os.getenv("APP_TITLE", "AI Data Analyzer")
APP_DESCRIPTION = os.getenv("APP_DESCRIPTION", "Intelligent data analysis and visualization powered by AI")

# Data Processing Configuration
MAX_FILE_SIZE_MB = 10
SUPPORTED_FORMATS = ['.csv', '.xlsx', '.json', '.txt']
