"""CLI, 서비스, 규칙, 외부 연동 사이에서 전달하는 데이터."""

from dataclasses import dataclass
from pathlib import Path
from typing import Literal


@dataclass(frozen=True)
class GenerationOptions:
    model: str | None = None
    temperature: float = 0.2
    max_tokens: int = 800
    safe_mode: bool = True
    context: str = ""


@dataclass(frozen=True)
class GenerationRequest:
    command: Literal["commit", "pr"]
    repo_path: Path
    options: GenerationOptions


@dataclass(frozen=True)
class FileChange:
    path: str
    diff: str


@dataclass(frozen=True)
class ChangeSet:
    changes: tuple[FileChange, ...]
    source: str = "working"
    warnings: tuple[str, ...] = ()

    @property
    def files(self) -> tuple[str, ...]:
        return tuple(change.path for change in self.changes)

    @property
    def diff(self) -> str:
        return "\n".join(change.diff for change in self.changes)


@dataclass(frozen=True)
class CommitDraft:
    title: str
    body: str = ""


@dataclass(frozen=True)
class PRDraft:
    title: str
    body: str


@dataclass(frozen=True)
class ValidationIssue:
    field: str
    message: str
