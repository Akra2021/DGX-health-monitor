from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class DgxSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="DGX_")

    dgx1_host: str = "dgx1.local"
    dgx1_port: int = 443
    dgx1_username: str = "admin"
    dgx1_password: str = ""
    dgx1_api_key: str = ""

    dgx2_host: str = "dgx2.local"
    dgx2_port: int = 443
    dgx2_username: str = "admin"
    dgx2_password: str = ""
    dgx2_api_key: str = ""

    request_timeout_seconds: int = 10
    retry_attempts: int = 3
    use_mock_data: bool = True


def get_settings() -> DgxSettings:
    return DgxSettings()
