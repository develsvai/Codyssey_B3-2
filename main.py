"""설정을 읽고 외부 연동 객체를 서비스에 연결하는 진입점."""

import logging

from gitgen.cli import parse_request, report_error, run
from gitgen.config import load_settings
from gitgen.errors import ConfigurationError
from gitgen.infrastructure.ai_client import AIClient
from gitgen.infrastructure.git_client import GitClient
from gitgen.service import GenerationService


def main(argv: list[str] | None = None) -> int:
    request = parse_request(argv)
    logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
    try:
        settings = load_settings(request.repo_path)
    except ConfigurationError as error:
        return report_error(error)

    service = GenerationService(
        git_client=GitClient(request.repo_path),
        ai_client=AIClient(
            settings.api_key, default_model=settings.model, timeout_seconds=settings.timeout_seconds,
            base_url=settings.base_url,
        ),
        secrets=(settings.api_key,),
    )
    return run(request, service)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise SystemExit(130)
