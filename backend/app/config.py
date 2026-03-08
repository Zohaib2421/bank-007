from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    mongo_uri: str = "mongodb://mongo:27017/bank007"
    mongo_db_name: str = "bank007"

    plaid_client_id: str = ""
    plaid_secret: str = ""
    plaid_env: str = "sandbox"

    fernet_key: str = ""

    backend_host: str = "0.0.0.0"
    backend_port: int = 8000

    agent_schedule_hour: int = 6
    agent_schedule_minute: int = 0

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
