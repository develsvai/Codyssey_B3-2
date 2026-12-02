"""생성 순서를 조율한다. 외부 연동 객체는 진입점에서 주입한다."""

from typing import Protocol

from gitgen.errors import FeatureNotImplementedError
from gitgen.models import ChangeSet, CommitDraft, GenerationOptions, PRDraft


class GitGateway(Protocol):
    def collect_changes(self) -> ChangeSet:
        """Git 변경 파일과 diff를 반환한다."""
        ...


class AIGateway(Protocol):
    def generate(self, prompt: str, options: GenerationOptions) -> str:
        """AI가 생성한 텍스트를 반환한다."""
        ...


class GenerationService:
    def __init__(self, git_client: GitGateway, ai_client: AIGateway) -> None:
        self._git = git_client
        self._ai = ai_client

    def generate_commit(self, options: GenerationOptions) -> CommitDraft | None:
        """예정: 수집 → safety → prompts → AI → output_rules, 변경 없으면 None."""
        raise FeatureNotImplementedError(
            "커밋 메시지 생성은 아직 구현되지 않았습니다. 현재는 계층 구조만 준비되어 있습니다."
        )

    def generate_pr(self, options: GenerationOptions) -> PRDraft | None:
        """예정: 수집 → safety → prompts → AI → output_rules, 변경 없으면 None."""
        raise FeatureNotImplementedError(
            "PR 초안 생성은 아직 구현되지 않았습니다. 현재는 계층 구조만 준비되어 있습니다."
        )
