"""Git 변경 내용과 사용자 맥락으로 프롬프트를 구성할 위치."""

from gitgen.errors import FeatureNotImplementedError
from gitgen.models import ChangeSet


def build_commit_prompt(changes: ChangeSet, context: str = "") -> str:
    """커밋 작성 지침과 변경 내용을 포함한 프롬프트를 반환한다."""
    raise FeatureNotImplementedError("커밋 프롬프트 구성은 구현 예정입니다.")


def build_pr_prompt(changes: ChangeSet, context: str = "") -> str:
    """Why/What/How to Test 양식과 변경 맥락을 포함한다."""
    raise FeatureNotImplementedError("PR 프롬프트 구성은 구현 예정입니다.")
