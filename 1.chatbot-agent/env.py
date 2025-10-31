import os
import dotenv

dotenv.load_dotenv()


# 환경변수 체크
def get_env_variable(key: str) -> str:
    value = os.getenv(key)
    if value is None:
        raise ValueError(
            f"{key} 환경변수가 설정되지 않았습니다 .env 파일을 확인해주세요."
        )
    return value


TELEGRAM_BOT_TOKEN = get_env_variable("TELEGRAM_BOT_TOKEN")
OPENAI_API_KEY = get_env_variable("OPENAI_API_KEY")
GEMINI_API_KEY = get_env_variable("GEMINI_API_KEY")
FIRECRAWL_API_KEY = get_env_variable("FIRECRAWL_API_KEY")
NAVER_API_CLIENT_ID = get_env_variable("NAVER_API_CLIENT_ID")
NAVER_API_SECRET_KEY = get_env_variable("NAVER_API_SECRET_KEY")
GOOGLE_SEARCH_API_KEY = get_env_variable("GOOGLE_SEARCH_API_KEY")
GOOGLE_SEARCH_CX = get_env_variable("GOOGLE_SEARCH_CX")

# 잘 출력 되는지 확인
# print(f"토큰: {TELEGRAM_BOT_TOKEN}")
