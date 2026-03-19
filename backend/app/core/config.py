from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str

    # Box service account (Client Credentials Grant)
    box_client_id: str
    box_client_secret: str
    box_enterprise_id: str
    box_folder_id: str

    # AWS Bedrock
    aws_access_key_id: str
    aws_secret_access_key: str
    aws_region: str = "us-east-1"
    bedrock_model_id: str = "us.anthropic.claude-sonnet-4-6"

    embedding_model: str = "all-MiniLM-L6-v2"

    class Config:
        env_file = ".env"


settings = Settings()
