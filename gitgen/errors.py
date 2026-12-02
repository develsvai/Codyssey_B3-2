"""계층 사이에서 전달하고 CLI에서 사용자에게 설명할 오류."""


class GitgenError(Exception):
    """사용자에게 안내할 수 있는 프로그램 오류의 기본형."""


class ConfigurationError(GitgenError):
    """필수 설정이 없거나 올바르지 않음."""


class GitCommandError(GitgenError):
    """Git 실행 또는 결과 수집 실패."""


class AIRequestError(GitgenError):
    """AI API 인증, 통신 또는 응답 처리 실패."""


class OutputValidationError(GitgenError):
    """생성 결과가 요구 형식을 만족하지 않음."""


class FeatureNotImplementedError(GitgenError):
    """기본 구조만 준비되어 아직 실행할 수 없는 기능."""
