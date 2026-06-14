from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    HRSKILLS_PAY_KEY_A: str
    HRSKILLS_PAY_KEY_B: str
    HRSKILLS_PAY_BASE_URL: str
    HRSKILLS_PAY_WEBHOOK_SECRET: str
    MONTANT_STAGE: int = 40000
    MONTANT_PREINSCRIPTION: int = 5000
    NOTIFY_URL: str

    class Config:
        env_file = ".env"

settings = Settings()