"""AI API 요청·응답 변환을 담당한다. 현재 네트워크 요청은 수행하지 않는다."""

from gitgen.errors import FeatureNotImplementedError
from gitgen.models import GenerationOptions


class AIClient:
    def __init__(self, api_key: str, default_model: str | None = None) -> None:
        self._api_key = api_key
        self._default_model = default_model

    def generate(self, prompt: str, options: GenerationOptions) -> str:
        """예정: 옵션 모델 > 기본 모델. 통신 실패는 AIRequestError로 변환한다."""
        raise FeatureNotImplementedError("AI API 연동은 구현 예정입니다.")
