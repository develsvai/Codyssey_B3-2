"""생성 순서를 조율한다. 외부 연동 객체는 진입점에서 주입한다."""

import logging
from collections.abc import Callable
from typing import Protocol, TypeVar

from gitgen.core.output_rules import parse_commit, parse_pr, validate_commit, validate_pr
from gitgen.core.prompts import build_commit_prompt, build_pr_prompt
from gitgen.core.safety import mask_sensitive_text, sanitize_changes
from gitgen.errors import GitgenError, OutputValidationError
from gitgen.models import ChangeSet, CommitDraft, GenerationOptions, PRDraft, ValidationIssue

logger = logging.getLogger(__name__)
Draft = TypeVar("Draft", CommitDraft, PRDraft)


class GitGateway(Protocol):
    def collect_changes(self) -> ChangeSet:
        """Git 변경 파일과 diff를 반환한다."""
        ...


class AIGateway(Protocol):
    def generate(self, prompt: str, options: GenerationOptions) -> str:
        """AI가 생성한 텍스트를 반환한다."""
        ...


class GenerationService:
    def __init__(
        self, git_client: GitGateway, ai_client: AIGateway, *, secrets: tuple[str, ...] = (),
    ) -> None:
        self._git = git_client
        self._ai = ai_client
        self._secrets = secrets

    def generate_commit(self, options: GenerationOptions) -> CommitDraft | None:
        return self._generate(options, build_commit_prompt, parse_commit, validate_commit)

    def generate_pr(self, options: GenerationOptions) -> PRDraft | None:
        return self._generate(options, build_pr_prompt, parse_pr, validate_pr)

    def _generate(
        self, options: GenerationOptions,
        build_prompt: Callable[[ChangeSet, str], str],
        parse: Callable[[str], Draft],
        validate: Callable[[Draft], list[ValidationIssue]],
    ) -> Draft | None:
        calls = 0
        try:
            changes = self._git.collect_changes()
            if not changes.changes:
                return None
            logger.info("Git 변경 수집: %s, %d개 파일", changes.source, len(changes.files))
            changes = sanitize_changes(changes, safe_mode=options.safe_mode, secrets=self._secrets)
            for warning in changes.warnings:
                logger.warning("%s", warning)
            if not changes.changes:
                raise GitgenError("전송 가능한 변경 사항이 없습니다. 제외 대상이 아닌 코드 변경을 선택하세요.")
            context = options.context
            if len(context) > 4_000:
                raise GitgenError("변경 배경은 4,000자 이내로 입력하세요.")
            if options.safe_mode:
                context = mask_sensitive_text(context, self._secrets)
            else:
                for secret in self._secrets:
                    if secret:
                        context = context.replace(secret, "[REDACTED]")
            base_prompt = build_prompt(changes, context)
            prompt = base_prompt
            for attempt in range(2):
                calls += 1
                logger.info("AI API 요청 %d/2", calls)
                raw = self._ai.generate(prompt, options)
                try:
                    draft = parse(raw)
                    issues = validate(draft)
                    if not issues:
                        return draft
                    reason = " ".join(issue.message for issue in issues)
                except OutputValidationError as error:
                    reason = str(error)
                if attempt == 0:
                    logger.warning("출력 형식 검사 실패. 한 번 재생성합니다.")
                    prompt = base_prompt + "\n\n이전 결과의 형식 오류를 고쳐 처음부터 다시 생성하세요: " + reason
            raise OutputValidationError("두 번 생성했지만 출력 규칙을 만족하지 못했습니다. " + reason)
        finally:
            logger.info("AI API 호출 횟수: %d", calls)
