"""환경설정 로딩. 환경변수 > .env.local > .env 순서로 적용한다."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import dotenv_values

from gitgen.errors import ConfigurationError


@dataclass(frozen=True)
class Settings:
    api_key: str = field(repr=False)
    model: str | None = None


def load_settings(project_root: Path) -> Settings:
    # 프로세스 환경을 변경하지 않고, 파일의 ${...} 문자열도 그대로 보존한다.
    values = {
        **dotenv_values(project_root / ".env", interpolate=False),
        **dotenv_values(project_root / ".env.local", interpolate=False),
        **os.environ,
    }
    api_key = (values.get("AI_API_KEY") or "").strip()
    if not api_key:
        raise ConfigurationError(
            "AI_API_KEY가 설정되지 않았습니다. "
            "환경변수 또는 프로젝트의 .env.local에 설정하세요."
        )
    model = (values.get("AI_MODEL") or "").strip() or None
    return Settings(api_key=api_key, model=model)
