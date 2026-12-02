"""설정을 읽고 외부 연동 객체를 서비스에 연결하는 진입점."""

from gitgen.cli import parse_request, report_error, run
from gitgen.config import load_settings
from gitgen.errors import ConfigurationError
from gitgen.infrastructure.ai_client import AIClient
from gitgen.infrastructure.git_client import GitClient
from gitgen.service import GenerationService


def main(argv: list[str] | None = None) -> int:
    request = parse_request(argv)
    try:
        settings = load_settings(request.repo_path)
    except ConfigurationError as error:
        return report_error(error)

    service = GenerationService(
        git_client=GitClient(request.repo_path),
        ai_client=AIClient(settings.api_key, default_model=settings.model),
    )
    return run(request, service)


if __name__ == "__main__":
    raise SystemExit(main())
