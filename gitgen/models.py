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


@dataclass(frozen=True)
class GenerationRequest:
    command: Literal["commit", "pr"]
    repo_path: Path
    options: GenerationOptions


@dataclass(frozen=True)
class ChangeSet:
    files: tuple[str, ...]
    diff: str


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
