"""AI 응답 파싱과 길이·섹션 검증. 내용은 임의로 자르거나 보충하지 않는다."""

import json
import re

from gitgen.errors import OutputValidationError
from gitgen.models import CommitDraft, PRDraft, ValidationIssue


def _parse(text: str, *, body_required: bool) -> tuple[str, str]:
    text = text.strip()
    fenced = re.fullmatch(r"```(?:json)?\s*\n(.*?)\n```", text, flags=re.DOTALL)
    if fenced:
        text = fenced.group(1)
    try:
        data = json.loads(text)
    except (ValueError, TypeError):
        raise OutputValidationError("응답이 올바른 JSON 객체가 아닙니다.") from None
    if not isinstance(data, dict) or not isinstance(data.get("title"), str):
        raise OutputValidationError("응답에는 문자열 title이 필요합니다.")
    body = data.get("body", None if body_required else "")
    if not isinstance(body, str):
        raise OutputValidationError("응답의 body는 문자열이어야 합니다.")
    return data["title"].strip(), body.strip()


def parse_commit(text: str) -> CommitDraft:
    return CommitDraft(*_parse(text, body_required=False))


def parse_pr(text: str) -> PRDraft:
    return PRDraft(*_parse(text, body_required=True))


def _common_issues(title: str, body: str, max_length: int) -> list[ValidationIssue]:
    issues = []
    if not title.strip() or len(title.splitlines()) != 1:
        issues.append(ValidationIssue("title", "제목은 비어 있지 않은 한 줄이어야 합니다."))
    if len(title) > max_length:
        issues.append(ValidationIssue("title", f"제목은 최대 {max_length}자여야 합니다."))
    if any((ord(char) < 32 and char not in "\n\t") or ord(char) == 127 for char in title + body):
        issues.append(ValidationIssue("text", "출력에 제어 문자를 포함하면 안 됩니다."))
    return issues


def _outside_code_blocks(body: str) -> list[str]:
    lines = []
    fence = None
    for line in body.splitlines():
        stripped = line.lstrip()
        if stripped.startswith(("```", "~~~")):
            marker = stripped[:3]
            if fence is None:
                fence = marker
            elif fence == marker:
                fence = None
            continue
        if fence is None:
            lines.append(line)
    return lines


def validate_commit(draft: CommitDraft) -> list[ValidationIssue]:
    issues = _common_issues(draft.title, draft.body, 72)
    if draft.body and not any(re.match(r"^\s*[-*+]\s+\S", line) for line in _outside_code_blocks(draft.body)):
        issues.append(ValidationIssue("body", "커밋 본문을 포함하면 핵심 변경 불릿을 최소 1개 넣으세요."))
    return issues


def validate_pr(draft: PRDraft) -> list[ValidationIssue]:
    issues = _common_issues(draft.title, draft.body, 80)
    expected = ["Why", "What", "How to Test"]
    headers = []
    bullets = {name: 0 for name in expected}
    current = None
    for line in _outside_code_blocks(draft.body):
        header = re.fullmatch(r"##\s+(.+?)\s*", line)
        if header:
            name = header.group(1)
            current = name if name in bullets else None
            if current:
                headers.append(current)
        elif line.startswith("#"):
            current = None
        elif current and re.match(r"^\s*[-*+]\s+\S", line):
            bullets[current] += 1
    if headers != expected:
        issues.append(ValidationIssue("body", "## Why, ## What, ## How to Test를 각각 한 번씩 이 순서로 포함하세요."))
    for name in expected:
        if not bullets[name]:
            issues.append(ValidationIssue("body", f"{name} 섹션에 내용 있는 불릿이 최소 1개 필요합니다."))
    return issues
