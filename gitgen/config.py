"""환경설정 로딩. 환경변수 > .env.local > .env 순서로 적용한다."""

import os
import math
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import dotenv_values

from gitgen.errors import ConfigurationError


@dataclass(frozen=True)
class Settings:
    api_key: str = field(repr=False)
    model: str = "gpt-5.4-mini"
    timeout_seconds: float = 45.0
    base_url: str = "https://copa.codyssey.kr/v1"


def load_settings(project_root: Path) -> Settings:
    try:
        sources = [
            os.environ,
            dotenv_values(project_root / ".env.local", interpolate=False),
            dotenv_values(project_root / ".env", interpolate=False),
        ]
    except (OSError, UnicodeError):
        raise ConfigurationError("환경설정 파일을 읽을 수 없습니다. 인코딩과 권한을 확인하세요.") from None

    def read(*names: str, default: str = "") -> str:
        for source in sources:
            for name in names:
                if name in source:
                    return (source[name] or "").strip()
        return default

    api_key = read("OPENAI_API_KEY", "AI_API_KEY", "API_KEY")
    if not api_key:
        raise ConfigurationError(
            "API Key가 설정되지 않았습니다. 환경변수 또는 .env.local에 "
            "OPENAI_API_KEY를 설정하세요. AI_API_KEY와 API_KEY도 지원합니다."
        )
    model = read("AI_MODEL", default="gpt-5.4-mini") or "gpt-5.4-mini"
    try:
        timeout = float(read("AI_TIMEOUT_SECONDS", default="45"))
    except ValueError:
        raise ConfigurationError("AI_TIMEOUT_SECONDS는 양의 숫자여야 합니다.") from None
    if not math.isfinite(timeout) or timeout <= 0:
        raise ConfigurationError("AI_TIMEOUT_SECONDS는 유한한 양수여야 합니다.")
    base_url = read("AI_BASE_URL", default="https://copa.codyssey.kr/v1").rstrip("/")
    try:
        parsed = urlsplit(base_url)
        parsed.port  # 잘못된 포트 표기도 설정 오류로 처리한다.
        valid = (
            parsed.scheme == "https" and parsed.hostname and parsed.username is None
            and parsed.password is None and not parsed.query and not parsed.fragment
        )
    except ValueError:
        valid = False
    if not valid:
        raise ConfigurationError("AI_BASE_URL에는 인증정보 없는 HTTPS API 주소를 설정하세요.")
    if not parsed.path:
        base_url += "/v1"
    if base_url.endswith("/chat/completions"):
        raise ConfigurationError("AI_BASE_URL에는 /chat/completions를 제외한 /v1까지의 주소를 넣으세요.")
    return Settings(api_key=api_key, model=model, timeout_seconds=timeout, base_url=base_url)
