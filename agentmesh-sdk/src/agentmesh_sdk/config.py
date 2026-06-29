from pydantic_settings import BaseSettings, SettingsConfigDict

class SDKSettings(BaseSettings):
    default_server_url: str = "ws://localhost:8000"
    default_heartbeat_interval: int = 10

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="AGENTMESH_",
        extra="ignore",
    )

settings = SDKSettings()
