"""Git 명령 실행과 응답을 ChangeSet으로 변환할 위치."""

from pathlib import Path

from gitgen.errors import FeatureNotImplementedError
from gitgen.models import ChangeSet


class GitClient:
    def __init__(self, repo_path: Path) -> None:
        self._repo_path = repo_path

    def collect_changes(self) -> ChangeSet:
        """예정: git status/diff 실행. 실패는 GitCommandError로 변환한다."""
        raise FeatureNotImplementedError("Git 변경 사항 수집은 구현 예정입니다.")
