"""외부 전송 전에 적용할 민감정보 처리 규칙."""

from gitgen.errors import FeatureNotImplementedError
from gitgen.models import ChangeSet


def sanitize_changes(changes: ChangeSet) -> ChangeSet:
    """마스킹 또는 전송 범위 제한을 적용한 변경 내용을 반환한다."""
    raise FeatureNotImplementedError("민감정보 처리 기능은 구현 예정입니다.")
