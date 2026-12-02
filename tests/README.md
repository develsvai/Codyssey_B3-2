# 검증 안내

가상환경 활성화 후 프로젝트 루트에서 실행합니다.

```bash
python -m unittest discover -s tests -v
python -m compileall -q main.py gitgen tests
```

## 자동 검증 범위

- `test_git_client.py`: 임시 저장소의 변경 없음, 첫 커밋 전 스테이징, 스테이징 우선,
  작업 디렉터리와 새 파일, 한글·공백·대괄호 경로, 이름 변경, 삭제, 바이너리, 병합 충돌.
- `test_core.py`: JSON 파싱, 제목 길이, PR 섹션과 불릿, 코드 블록 안의 가짜 섹션,
  제어 문자, 민감정보 마스킹, 경로 제외, 전송량 제한, 긴 한 줄 입력.
- `test_service.py`: API 호출 없는 조기 종료, 프롬프트 전송 전 마스킹,
  한 번 재생성, 두 번 실패 시 종료, API 오류의 무재시도와 호출 횟수 로그.
- `test_ai_client.py`: Codyssey Chat Completions 요청 필드, 인증 헤더, 모델 선택,
  출력 추출, 400/401/403/404/429/500 오류, 연결·타임아웃·불완전 응답·거절 처리.
- `test_config_cli.py`: 키 이름 호환, 설정 출처 우선순위, 빈 키·잘못된 타임아웃,
  CLI 종료 코드, 실제 Git → 설정 → 서비스 → 가짜 HTTP 응답 → 터미널 출력의 통합 흐름.

테스트는 가짜 키와 응답만 사용하며 외부 API에 연결하지 않습니다.
Python 3.10 구문 호환성을 확인했고, 실행 검증 환경은 Python 3.14.4입니다.

## 실제 Codyssey API 호출 확인

2026-12-03에 직접 만든 작은 이름 공백 제거 예제 diff로 실호출을 검증했습니다.
사용자 제공 `Codyssey_api.pdf`에 따라 `https://copa.codyssey.kr/v1/chat/completions`를 사용했습니다.
기존 `.env.local`의 `API_KEY`를 변경하지 않고 커밋·PR 요청이 모두 성공했습니다.

- 모델: `gpt-5.4-mini`, temperature: `0.2`.
- 커밋: max_tokens `300`, 제목·본문 생성 및 최대 72자 규칙 통과.
- PR: max_tokens `800`, 최대 80자 제목 및 Why/What/How to Test와 불릿 규칙 통과.
- 실제 저장소 내용은 전송하지 않았으며 테스트 완료를 지어내지 않는 문구도 확인했습니다.

초기 401은 키 오류가 아니라 Codyssey 가상 키를 공식 OpenAI 주소로 보낸 것이 원인이었습니다.
Codyssey에서 지원하지 않는 추가 필드는 400 unsupported_feature를 반환하여 제거했습니다.
최종 구현은 `model/messages/temperature/max_tokens`만 전송하고 JSON을 직접 검증합니다.

실제 생성된 커밋 제목: `fix: 이름 양끝 공백 제거 후 인사하도록 수정`.
실제 생성된 PR 제목: `입력 이름의 양끝 공백을 제거하도록 greet 수정`.

## 파라미터 비교

같은 작은 변경을 스테이징한 상태에서 다음과 같이 비교합니다. 실제 호출은 비용이 발생합니다.

```bash
python main.py commit --temperature 0.2 --max-tokens 300
python main.py commit --temperature 0.8 --max-tokens 300
python main.py commit --temperature 0.2 --max-tokens 800
```

재현 가능한 비교를 위해 변경 내용, 모델, 맥락을 고정하고 한 번에 파라미터 하나만 바꾸세요.
첫 번째와 두 번째는 temperature, 첫 번째와 세 번째는 max-tokens만 바꾸는 비교입니다.
temperature는 다양성에 영향을 주고 출력 길이를 직접 보장하지 않습니다.
max-tokens는 목표 길이가 아닌 상한이며 너무 작으면 응답이 잘릴 수 있습니다.
생성 결과는 확률적이므로 반복 실행이 완전히 같은 문장을 보장하지 않습니다.
