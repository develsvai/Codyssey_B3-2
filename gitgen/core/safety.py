"""전송 제외, 민감정보 마스킹과 입력 크기 제한을 적용하는 순수 함수."""

import re
from pathlib import PurePosixPath

from gitgen.models import ChangeSet, FileChange


def is_excluded_path(path: str) -> bool:
    parts = tuple(part.lower() for part in PurePosixPath(path.replace("\\", "/")).parts)
    return any(
        part in {".git", ".loom", ".aws", ".ssh"}
        or part == ".env" or part.startswith(".env.")
        or part.lower() in {"credentials", "credentials.json", "secrets.json", "id_rsa", "id_ed25519"}
        or part.lower().endswith((".pem", ".key", ".p12", ".pfx"))
        for part in parts
    )


def mask_sensitive_text(text: str, secrets: tuple[str, ...] = ()) -> str:
    for secret in secrets:
        if secret:
            text = text.replace(secret, "[REDACTED]")
    text = re.sub(
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----",
        "[REDACTED PRIVATE KEY]", text, flags=re.DOTALL,
    )
    text = re.sub(r"\b(?:sk-[A-Za-z0-9_-]{10,}|gh[pousr]_[A-Za-z0-9_]{10,}|AKIA[A-Z0-9]{16})\b", "[REDACTED]", text)
    text = re.sub(
        r'''(?im)(?<![\w.-])((?:[\w.-]{0,80}(?:api[_-]?key|secret|password|passwd|access[_-]?token|auth[_-]?token|token))\s*["']?\s*[:=]\s*)(?:"[^"\r\n]*"|'[^'\r\n]*'|[^\s,;#]+)''',
        r'\1"[REDACTED]"', text,
    )
    text = re.sub(r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]+=*", "Bearer [REDACTED]", text)
    return re.sub(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", "[REDACTED EMAIL]", text)


def sanitize_changes(
    changes: ChangeSet, *, safe_mode: bool = True, secrets: tuple[str, ...] = (),
) -> ChangeSet:
    """기본 모드: 최대 10파일/200줄/20,000자. 제외 경로는 모든 모드에 적용."""
    max_files, remaining_lines, remaining_chars = (10, 200, 20_000) if safe_mode else (200, 10_000, 200_000)
    cleaned = []
    warnings = list(changes.warnings)
    excluded = 0
    truncated = False
    for change in changes.changes:
        if is_excluded_path(change.path):
            excluded += 1
            continue
        if len(cleaned) >= max_files or remaining_lines <= 0 or remaining_chars <= 0:
            truncated = True
            continue
        text, path = change.diff, change.path
        if safe_mode:
            text = mask_sensitive_text(text, secrets)
            path = mask_sensitive_text(path, secrets)
        else:
            for secret in secrets:
                if secret:
                    text, path = text.replace(secret, "[REDACTED]"), path.replace(secret, "[REDACTED]")
        lines = text.splitlines()
        limited = "\n".join(lines[:remaining_lines])[:remaining_chars]
        if len(lines) > remaining_lines or len(limited) < len("\n".join(lines)):
            truncated = True
        remaining_lines -= len(limited.splitlines())
        remaining_chars -= len(limited)
        if limited.strip():
            cleaned.append(FileChange(path, limited))
    if excluded:
        warnings.append(f"설정·자격증명·Loom 기록 {excluded}개 파일을 전송에서 제외했습니다.")
    if truncated:
        warnings.append("전송량 제한으로 변경 내용 일부만 포함했습니다. 필요한 파일만 스테이징해 범위를 줄일 수 있습니다.")
    if not safe_mode:
        warnings.append("안전 모드가 꺼져 있어 일반 민감정보 패턴 마스킹은 적용하지 않습니다.")
    return ChangeSet(tuple(cleaned), source=changes.source, warnings=tuple(warnings))
