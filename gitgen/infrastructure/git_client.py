"""읽기 전용 Git 명령으로 스테이징 또는 작업 디렉터리 변경을 수집한다."""

import os
import subprocess
from pathlib import Path

from gitgen.errors import GitCommandError
from gitgen.models import ChangeSet, FileChange


class GitClient:
    def __init__(self, repo_path: Path) -> None:
        self._repo_path = repo_path.resolve()

    def collect_changes(self) -> ChangeSet:
        """스테이징이 있으면 그것만, 없으면 추적 변경과 미추적 파일을 사용한다."""
        if not (self._repo_path / ".git").exists():
            raise GitCommandError("Git 프로젝트 루트 디렉터리에서 실행하세요.")
        status = self._git("status", "--porcelain=v1", "-z", "--untracked-files=all")
        records = status.split("\0")
        staged = False
        untracked = []
        index = 0
        while index < len(records):
            record = records[index]
            index += 1
            if not record:
                continue
            state, path = record[:2], record[3:]
            if "U" in state or state in {"AA", "DD"}:
                raise GitCommandError("병합 충돌을 해결한 뒤 다시 실행하세요.")
            if state == "??":
                untracked.append(path)
            elif state[0] != " ":
                staged = True
            if "R" in state or "C" in state:
                index += 1
        scope = ("--cached",) if staged else ()
        tracked = self._git("diff", *scope, "--no-renames", "--name-only", "-z")
        paths = [path for path in tracked.split("\0") if path]
        if not staged:
            paths.extend(untracked)
        paths = list(dict.fromkeys(paths))
        if len(paths) > 200:
            raise GitCommandError("변경 파일이 200개를 초과합니다. 필요한 파일만 스테이징하세요.")
        changes = []
        for path in paths:
            if path in untracked and not staged:
                diff = self._git(
                    "diff", "--no-index", "--no-ext-diff", "--no-textconv",
                    "--no-color", "--", os.devnull, path, allowed_codes=(0, 1),
                )
            else:
                diff = self._git(
                    "diff", *scope, "--no-ext-diff", "--no-textconv", "--no-color",
                    "--no-renames", "--", path,
                )
            if diff:
                changes.append(FileChange(path, diff))
        return ChangeSet(tuple(changes), source="staged" if staged else "working")

    def _git(self, *args: str, allowed_codes: tuple[int, ...] = (0,)) -> str:
        try:
            result = subprocess.run(
                ["git", "--literal-pathspecs", *args], cwd=self._repo_path,
                capture_output=True, timeout=20, check=False,
                env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0"},
            )
        except FileNotFoundError:
            raise GitCommandError("Git을 찾을 수 없습니다. Git 설치와 PATH를 확인하세요.") from None
        except subprocess.TimeoutExpired:
            raise GitCommandError("Git 명령이 20초 안에 끝나지 않았습니다.") from None
        except OSError:
            raise GitCommandError("Git 실행에 실패했습니다. 경로와 파일 권한을 확인하세요.") from None
        if result.returncode not in allowed_codes:
            raise GitCommandError(
                f"git {args[0]} 실패 (종료 코드 {result.returncode}). 저장소 상태를 확인하세요."
            )
        if len(result.stdout) > 2_000_000:
            raise GitCommandError("Git 변경 내용이 너무 큽니다. 변경을 작게 나누어 스테이징하세요.")
        return result.stdout.decode("utf-8", errors="replace")
