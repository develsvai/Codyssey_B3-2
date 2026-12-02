# Git 변경 사항 기반 커밋·PR 초안 생성기

Python CLI 과제의 기본 계층 구조입니다. 현재 명령·옵션 파싱, 설정 로딩,
객체 연결과 미구현 안내까지 동작합니다. Git 수집, 프롬프트 구성, 민감정보 처리,
AI 호출과 결과 검증은 명시적으로 오류를 반환하는 함수 틀로 준비되어 있습니다.
현재 실행으로 API 요청이나 실제 커밋·PR 생성이 이루어지지는 않습니다.

## 계층과 파일 구조

```text
main.py                         # 설정 로딩과 객체 연결
gitgen/
├── cli.py                      # 입력, 결과 표시, 종료 코드
├── service.py                  # 생성 흐름, Git/AI 인터페이스
├── config.py                   # 환경설정 로딩
├── models.py                   # 계층 사이에 전달하는 데이터
├── errors.py                   # 프로그램 오류 유형
├── core/
│   ├── prompts.py              # 프롬프트 구성 규칙
│   ├── output_rules.py         # 내용 파싱·검증·후처리 규칙
│   └── safety.py               # 전송 전 민감정보 처리 규칙
└── infrastructure/
    ├── git_client.py           # Git 명령 실행
    └── ai_client.py            # AI API 통신
```

`main.py`가 GitClient와 AIClient를 생성해 GenerationService에 주입합니다.
CLI는 명령을 GenerationRequest로 변환하여 서비스를 호출하고 결과를 출력합니다.
서비스는 향후 아래 흐름을 조율합니다.

```text
변경 수집 → 전송 전 민감정보 처리 → 프롬프트 구성 → AI 호출 → 결과 검증 → 반환
```

- CLI: 화면 표시와 종료 코드를 담당합니다.
- Service: 순서, 변경 없음 처리, 재생성 여부와 호출 횟수를 조율합니다.
- Core: 값만 받아 가공하거나 검사합니다. Git 실행, HTTP 호출, 환경변수 접근을 하지 않습니다.
- Infrastructure: 외부 응답을 내부 데이터로 바꾸고 외부 오류를 프로그램 오류로 변환합니다.

제목 길이와 PR 섹션 규칙은 Core, 터미널 헤더와 구분선은 CLI에 둡니다.
서비스는 `Protocol`로 정의한 GitGateway/AIGateway를 사용하므로 테스트용 구현을 주입할 수 있습니다.
`None` 반환은 변경 사항 없음, 정상 생성 결과는 CommitDraft/PRDraft로 표현합니다.
환경설정의 Settings는 API Key를 `repr`에 포함하지 않습니다.

## 설치와 설정

Python 3.10 이상을 사용합니다.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

`.env.example`을 참고해 프로젝트 루트의 `.env.local`에 `AI_API_KEY`를 설정하세요.
기존 `.env.local`이 있다면 해당 파일을 사용합니다. 모델 기본값은 `AI_MODEL`로 설정할 수 있습니다.
API 제공자와 모델은 아직 고정하지 않았습니다.

설정 우선순위는 **프로세스 환경변수 > .env.local > .env**입니다.
빈 환경변수도 명시적인 설정으로 취급하므로 `AI_API_KEY`가 비어 있으면 오류로 종료합니다.
파일의 `${...}` 문자열은 치환하지 않고 그대로 읽습니다.
설정 로딩은 프로세스 환경변수를 변경하지 않습니다.

`.env`와 `.env.local` 등 로컬 설정 파일은 Git에서 제외되며 `.env.example`만 추적합니다.
키를 코드나 로그에 넣지 마세요. 향후 diff 전송 시에도 별도로 민감정보를 처리해야 합니다.

## 실행

프로젝트 루트에서 실행합니다. 도움말은 API Key 없이 사용할 수 있습니다.

```bash
python main.py --help
python main.py commit --help
python main.py pr --help
python main.py commit --temperature 0.2 --max-tokens 300
python main.py pr --model YOUR_MODEL --safe-mode
```

| 옵션 | 기본값 | 의미 |
| --- | --- | --- |
| `--model` | `AI_MODEL` 설정 | 사용할 모델 이름, 실제 요청 연결은 구현 예정 |
| `--temperature` | `0.2` | 0~2 범위의 생성 다양성 값 |
| `--max-tokens` | `800` | 양의 정수로 지정하는 출력 토큰 상한 |
| `--safe-mode` / `--no-safe-mode` | 켜짐 | 전송 전 민감정보 처리 선택, 처리 기능은 구현 예정 |

실제 API를 연결할 때 모델별 파라미터 지원 범위와 요청 필드 변환은 AIClient에서 처리합니다.
현재 `safe-mode`는 옵션만 준비되어 있으며, 어떤 모드에서도 외부 전송은 수행하지 않습니다.

키가 없으면 다음 안내와 함께 종료 코드 1을 반환합니다.

```text
[ERROR] AI_API_KEY가 설정되지 않았습니다. 환경변수 또는 프로젝트의 .env.local에 설정하세요.
```

키가 설정된 상태에서는 생성 명령이 다음 안내와 함께 종료 코드 3을 반환합니다.

```text
[ERROR] 커밋 메시지 생성은 아직 구현되지 않았습니다. 현재는 계층 구조만 준비되어 있습니다.
[ERROR] PR 초안 생성은 아직 구현되지 않았습니다. 현재는 계층 구조만 준비되어 있습니다.
```

두 줄은 각각 `commit`, `pr` 명령의 출력 예시입니다. 실제 생성 결과 예시는 기능 구현 후 추가합니다.
잘못된 CLI 옵션은 종료 코드 2, 도움말은 종료 코드 0을 반환합니다.
향후 생성 결과가 검증되거나 변경 사항이 없을 때도 정상 종료 코드 0을 반환합니다.

## 다음 구현 위치

1. `infrastructure/git_client.py`: 수집할 Git 변경 범위를 결정하고 status/diff 연결.
2. `core/safety.py`, `core/prompts.py`: 전송 전 처리와 커밋·PR 프롬프트 구현.
3. `infrastructure/ai_client.py`: 선택한 제공자의 인증·요청·응답·오류 처리.
4. `core/output_rules.py`: 파싱과 길이·섹션 검사 구현.
5. `service.py`: 위 기능을 연결하고 변경 없음·재생성 정책 적용.

검증 방법과 향후 테스트 경계는 [tests/README.md](tests/README.md)를 참고하세요.
