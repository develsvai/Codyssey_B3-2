# Git 변경 사항 기반 커밋·PR 초안 생성기

Python CLI로 Git 변경 사항을 수집하고 Codyssey의 OpenAI 호환 API를 호출해 커밋 메시지와 PR 초안을 출력합니다.
생성된 내용은 길이와 형식을 검사하며, 실패하면 한 번 재생성합니다.
실제 커밋, push, GitHub PR 생성은 사용자가 검토 후 수행합니다.

## 설치와 설정

Python 3.10 이상과 Git이 필요합니다.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

프로젝트 루트의 `.env.local`에 다음 값을 설정하세요. 기존 파일이 있다면 필요한 값만 수정합니다.
`.env.example`에는 비밀값 없는 설정 예시가 있습니다.

```dotenv
OPENAI_API_KEY=Codyssey에서_발급받은_가상_키
AI_BASE_URL=https://copa.codyssey.kr/v1
AI_MODEL=gpt-5.4-mini
AI_TIMEOUT_SECONDS=45
```

- 기존 `AI_API_KEY`, `API_KEY` 이름도 지원합니다.
- 설정 출처 우선순위: **프로세스 환경변수 > .env.local > .env**.
- 같은 출처에 여러 키 이름이 있으면 `OPENAI_API_KEY > AI_API_KEY > API_KEY` 순서입니다.
- 상위 출처에 빈 키가 명시되어 있으면 하위 출처의 키로 대체하지 않고 오류로 종료합니다.
- 설정 파일은 Git에서 제외합니다. `Settings`의 문자열 표현에도 키를 노출하지 않습니다.
- `.env` 파일 안의 `${...}` 문자열은 치환하지 않고 그대로 읽습니다.

Codyssey API 콘솔에서 발급한 가상 키는 **Codyssey 주소로** 전송해야 합니다.
기본 주소는 `https://copa.codyssey.kr/v1`이며 실제 요청은 `/chat/completions`로 보냅니다.
`AI_BASE_URL`에 호스트 주소만 넣으면 `/v1`을 붙입니다. 전체 `/chat/completions` 경로는 넣지 않습니다.
공식 OpenAI 주소에 Codyssey 키를 보내면 인증되지 않습니다.

Python 표준 라이브러리로 HTTP 요청을 보내므로 요청 JSON과 응답 처리 과정을
`gitgen/infrastructure/ai_client.py`에서 확인할 수 있습니다.
기본 모델은 Codyssey 모델 목록에 있는 `gpt-5.4-mini`입니다.
`model`, `messages`, `temperature`, `max_tokens`만 전송하고
`choices[0].message.content`에서 결과를 읽습니다.

Codyssey는 OpenAI의 모든 API나 선택 필드를 지원하지 않습니다. Responses API 대신 문서의
Chat Completions를 사용하며, 추가 기능 필드를 보내면 `unsupported_feature` 오류가 발생할 수 있습니다.
JSON 출력은 프롬프트에서 요청하고 Core에서 파싱·검증합니다.
`--model`로 교체할 때는 Codyssey 콘솔의 모델 ID와 해당 모델의 파라미터 지원을 확인하세요.

참고: 사용자 제공 `Codyssey_api.pdf`의 Endpoint reference와 텍스트(OpenAI) 예제,
[Codyssey API 콘솔](https://usr.codyssey.kr/public-api-console),
[OpenAI Chat Completions 기본 형식](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create).

## 실행

Git 프로젝트의 루트에서 실행합니다. 도움말에는 API Key가 필요하지 않습니다.

```bash
python main.py --help
python main.py commit --help
python main.py pr --help
python main.py commit --context "이름 입력의 앞뒤 공백으로 발생하는 오류 수정"
python main.py pr --context "입력 정규화 요구사항 반영" --max-tokens 1000
python main.py commit --model gpt-5.4-mini --temperature 0.8 --max-tokens 400
```

| 옵션 | 기본값 | 의미 |
| --- | --- | --- |
| `--model` | `AI_MODEL` 또는 `gpt-5.4-mini` | 사용할 모델 |
| `--temperature` | `0.2` | 0~2 범위의 생성 다양성 값 |
| `--max-tokens` | `800` | 출력 토큰 상한, 16 이상의 정수 |
| `--context` | 빈 문자열 | 변경 배경·요구사항, 최대 4,000자 |
| `--safe-mode` / `--no-safe-mode` | 켜짐 | 일반 민감정보 마스킹과 전송량 제한 |

결과는 표준 출력(stdout), 진행·경고·오류·API 호출 횟수는 표준 오류(stderr)에 출력합니다.

```bash
python main.py pr --context "오류 처리 개선" > pr-draft.txt
```

출력 파일이 저장소 안에 생기면 다음 실행의 미추적 변경에 포함될 수 있습니다.
특정 변경만 요약하려면 해당 파일을 먼저 스테이징하세요.

## Git 수집 범위

1. `git status --porcelain=v1 -z`로 변경 상태를 확인합니다.
2. 스테이징된 변경이 있으면 **스테이징된 내용만** `git diff --cached`로 수집합니다.
3. 스테이징이 없으면 추적 중인 파일의 작업 디렉터리 변경과 미추적 파일을 수집합니다.
4. 새 파일은 `git diff --no-index`로 비교합니다. 스테이징, 파일 수정 등 쓰기 작업은 하지 않습니다.
5. 삭제와 이름 변경도 처리하며, 바이너리는 Git이 제공하는 변경 정보만 사용합니다.

따라서 이 도구의 PR 초안은 **선택된 미커밋 변경**에 대한 설명입니다.
브랜치의 기존 커밋 전체나 기본 브랜치와의 차이를 자동 수집하지 않습니다.
변경이 없으면 API를 호출하지 않고 `변경 사항이 없습니다.`를 출력합니다.
병합 충돌이 있거나 프로젝트 루트가 아니면 먼저 해결 방법을 안내합니다.

## 안전 모드와 비용

기본 안전 모드는 API Key 형태, 비밀번호·토큰 대입문, 이메일, 개인키 블록을 마스킹합니다.
최대 **10개 파일, diff 200줄, 20,000자**를 포함하며 잘린 경우 경고와 프롬프트에 알립니다.
마스킹은 알려진 패턴에 대한 처리이므로 모든 개인정보나 비밀값을 탐지하지는 못합니다.
코드를 외부 API로 보내도 되는지 사용자가 확인해야 합니다.

모든 모드에서 `.env*`, `.git`, `.loom`, `.aws`, `.ssh`, 주요 자격증명·개인키 경로는 제외합니다.
실행에 사용 중인 API Key도 프롬프트에서 제거합니다.
`--no-safe-mode`에서는 일반 패턴 마스킹을 끄며 전송 한도는 200개 파일/10,000줄/200,000자입니다.
Git 변경 파일이 200개를 넘거나 단일 명령 출력이 2MB를 초과하면 범위를 줄이도록 안내합니다.
제외 후 전송 가능한 변경이 없으면 API를 호출하지 않습니다.

- 일반 생성: API 1회.
- JSON 파싱 또는 길이·구조 검사 실패: 한 번만 재생성, 합계 최대 2회.
- 인증·네트워크·요청 한도 오류: 자동 재시도 없음.
- 출력 토큰 상한으로 응답이 잘리면 결과를 사용하지 않고 `--max-tokens`를 늘리도록 안내.

## 출력 규칙과 예시

커밋 제목은 50자 이내 권장, 최대 72자입니다. 본문은 선택이며 포함하면 변경 불릿이 필요합니다.
PR 제목은 최대 80자이며 본문에 `Why`, `What`, `How to Test` 섹션과 각각 최소 1개 불릿이 필요합니다.
제목을 잘라 의미를 손상하거나 부족한 내용을 프로그램이 지어내는 대신, 검사 후 재생성합니다.
두 번 모두 규칙을 어기면 오류로 종료합니다.

아래는 사용 형식을 보여주는 예시이며 실제 API 생성 결과를 증빙하는 내용은 아닙니다.

```text
--- Commit Message ---
fix: 이름 입력의 앞뒤 공백 제거

- 인사 문구를 만들기 전에 입력 이름의 공백 제거
```

```text
--- PR Title ---
fix: 이름 입력 공백 처리

--- PR Body ---
## Why
- 이름 앞뒤 공백이 인사 문구에 포함되는 문제를 줄입니다.

## What
- example.py에서 이름에 strip()을 적용합니다.

## How to Test
- 공백이 포함된 이름을 입력해 출력 문구에 불필요한 공백이 없는지 확인합니다.
```

`--context`가 없으면 AI가 변경 배경을 알 수 없으므로 작성자 확인이 필요하다고 표시하도록 요청합니다.
테스트 방법 제안과 실제 테스트 통과 여부도 구분하도록 지시합니다. 최종 내용은 사람이 검토해야 합니다.

## 계층과 의존 관계

```text
main.py                         # 설정 읽기와 객체 연결
 gitgen/
 ├── cli.py                     # 입력, 결과 표시, 종료 코드
 ├── service.py                 # 생성 순서와 재생성 횟수 조율
 ├── config.py                  # 환경설정
 ├── models.py                  # 요청·파일별 변경·초안·검사 결과
 ├── errors.py                  # 프로그램 오류
 ├── core/
 │   ├── prompts.py             # 프롬프트 구성
 │   ├── output_rules.py        # JSON 파싱과 출력 규칙
 │   └── safety.py              # 제외·마스킹·전송량 제한
 └── infrastructure/
     ├── git_client.py          # Git 프로세스 호출
     └── ai_client.py           # Codyssey 호환 HTTP 요청과 응답 변환
```

`main.py`에서 실제 GitClient와 AIClient를 만들어 서비스에 주입합니다.
Service는 GitGateway/AIGateway Protocol과 Core 함수에 의존하고, 외부 구현을 직접 생성하지 않습니다.
CLI는 GenerationService를 호출하며 반환된 CommitDraft/PRDraft를 표시합니다.
Core는 외부 입출력이 없는 함수여서 네트워크 없이 규칙을 검증할 수 있습니다.

## 오류와 검증

| 상황 | 종료 코드 | 대응 |
| --- | --- | --- |
| 성공, 변경 없음, 도움말 | 0 | 초안 검토 또는 변경 만들기 |
| 키 누락, Git/API 오류, 출력 검증 실패 | 1 | stderr의 안내에 따라 설정·변경 확인 |
| 잘못된 CLI 옵션 | 2 | 도움말 확인 |
| 사용자가 중단 | 130 | 필요하면 다시 실행 |

401은 키 발급처와 AI_BASE_URL의 일치 여부, 403은 접근 권한, 404는 모델 이름·권한,
429는 요청 한도·잔여 토큰을 확인하세요.
400은 모델과 파라미터의 호환성을 확인하세요. 원본 API 오류 본문과 키는 출력하지 않습니다.

```bash
python -m unittest discover -s tests -v
python -m compileall -q main.py gitgen tests
```

테스트는 임시 Git 저장소와 가짜 HTTP 응답을 사용합니다. 테스트 실행에 실제 API Key나 비용은 필요하지 않습니다.
[검증 안내](tests/README.md)에 테스트 범위와 실호출 확인 상태를 기록했습니다.
