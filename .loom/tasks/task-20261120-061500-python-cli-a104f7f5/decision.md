# 구현 결정

- 사용자가 채팅에서 승인한 CLI + Service + Core + Infrastructure 구조를 적용했습니다.
- 기존 PENDING Task의 범위와 이번 요청이 일치하므로 동일 Task를 foreground로 실행했습니다.
- Service는 Protocol로 Git/AI 기능 경계를 정의하며 실제 객체는 main.py에서 주입합니다.
- 계층 간 데이터는 dataclass로 전달하고 CLI의 argparse 객체나 API 응답 객체가 서비스로 유입되지 않도록 했습니다.
- Core는 프롬프트·출력 규칙·민감정보 처리 함수로 분리하고, 터미널 표현은 CLI에 둡니다.
- 환경설정은 프로세스 환경변수 > .env.local > .env 순서입니다. 설정 객체 repr에서 API Key를 제외하고 환경을 직접 변경하지 않습니다.
- 실제 Git 실행과 AI 호출 등 기존 Task의 범위 밖 기능은 명시적인 미구현 오류로 남깁니다.
- 모델·제공자는 아직 고정하지 않고 AIClient 경계에서 후속 구현하도록 했습니다.
- 기존 .loom 제외 규칙은 유지하고, Task에 관련된 workflow 기록만 명시적으로 Git에 포함합니다.
