"""명령 해석, 서비스 호출, 터미널 출력과 종료 코드를 담당한다."""

import argparse
import math
import sys
from pathlib import Path

from gitgen.errors import GitgenError
from gitgen.models import CommitDraft, GenerationOptions, GenerationRequest, PRDraft
from gitgen.service import GenerationService


def _temperature(value: str) -> float:
    number = float(value)
    if not math.isfinite(number) or not 0 <= number <= 2:
        raise argparse.ArgumentTypeError("temperature는 0~2 사이의 유한한 값이어야 합니다.")
    return number


def _positive_int(value: str) -> int:
    number = int(value)
    if number < 16:
        raise argparse.ArgumentTypeError("max-tokens는 16 이상의 정수여야 합니다.")
    return number


def parse_request(argv: list[str] | None = None) -> GenerationRequest:
    defaults = GenerationOptions()
    parser = argparse.ArgumentParser(
        description="Git 변경 사항 기반 커밋·PR 초안 생성기"
    )
    commands = parser.add_subparsers(dest="command", required=True)
    for name, description in (
        ("commit", "커밋 메시지 초안 생성"),
        ("pr", "PR 제목과 본문 초안 생성"),
    ):
        command = commands.add_parser(name, help=description, description=description)
        command.add_argument("--model", help="AI 모델 이름 (기본: AI_MODEL 설정)")
        command.add_argument("--context", default="", help="변경 배경이나 요구사항 (최대 4,000자)")
        command.add_argument(
            "--temperature", type=_temperature, default=defaults.temperature,
            help=f"생성 다양성 설정, 0~2 (기본: {defaults.temperature})",
        )
        command.add_argument(
            "--max-tokens", type=_positive_int, default=defaults.max_tokens,
            help=f"출력 토큰 상한 (기본: {defaults.max_tokens})",
        )
        command.add_argument(
            "--safe-mode", action=argparse.BooleanOptionalAction,
            default=defaults.safe_mode,
            help="민감정보 마스킹과 10파일/200줄 전송 제한 (기본: 켜짐)",
        )
    args = parser.parse_args(argv)
    return GenerationRequest(
        command=args.command,
        repo_path=Path.cwd(),
        options=GenerationOptions(
            model=args.model,
            temperature=args.temperature,
            max_tokens=args.max_tokens,
            safe_mode=args.safe_mode,
            context=args.context,
        ),
    )


def run(request: GenerationRequest, service: GenerationService) -> int:
    try:
        if request.command == "commit":
            draft = service.generate_commit(request.options)
        else:
            draft = service.generate_pr(request.options)
    except GitgenError as error:
        return report_error(error)

    if draft is None:
        print("변경 사항이 없습니다.")
    else:
        render_draft(draft)
        print("[INFO] AI 초안입니다. 변경 내용과 테스트 방법을 검토한 뒤 사용하세요.", file=sys.stderr)
    return 0


def render_draft(draft: CommitDraft | PRDraft) -> None:
    """내용 검증은 Core에서 수행하고, 여기서는 화면에 표시한다."""
    if isinstance(draft, CommitDraft):
        print("--- Commit Message ---")
        print(draft.title)
        if draft.body:
            print(f"\n{draft.body}")
    else:
        print("--- PR Title ---")
        print(draft.title)
        print(f"\n--- PR Body ---\n{draft.body}")


def report_error(error: GitgenError, exit_code: int = 1) -> int:
    print(f"[ERROR] {error}", file=sys.stderr)
    return exit_code
