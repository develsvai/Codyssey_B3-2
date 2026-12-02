"""생성 내용 파싱·검증·후처리 규칙. 터미널 출력은 CLI가 담당한다."""

from gitgen.errors import FeatureNotImplementedError
from gitgen.models import CommitDraft, PRDraft, ValidationIssue


def parse_commit(text: str) -> CommitDraft:
    raise FeatureNotImplementedError("커밋 응답 파싱은 구현 예정입니다.")


def parse_pr(text: str) -> PRDraft:
    raise FeatureNotImplementedError("PR 응답 파싱은 구현 예정입니다.")


def validate_commit(draft: CommitDraft) -> list[ValidationIssue]:
    """제목 한 줄, 권장 50자·최대 72자 등의 규칙을 검사한다."""
    raise FeatureNotImplementedError("커밋 출력 검증은 구현 예정입니다.")


def validate_pr(draft: PRDraft) -> list[ValidationIssue]:
    """제목 최대 80자, 필수 섹션과 섹션별 불릿을 검사한다."""
    raise FeatureNotImplementedError("PR 출력 검증은 구현 예정입니다.")
