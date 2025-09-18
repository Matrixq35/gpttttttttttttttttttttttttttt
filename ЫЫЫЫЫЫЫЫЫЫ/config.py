from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    BOT_TOKEN: str
    DATABASE_URL: str   # ← теперь просто строка, а не PostgresDsn
    TWOCAPTCHA_API_KEY: str
    GRASS_API_BASE: str = "https://api.grass.io"
    PROXY_FILE: str = "proxy.txt"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
