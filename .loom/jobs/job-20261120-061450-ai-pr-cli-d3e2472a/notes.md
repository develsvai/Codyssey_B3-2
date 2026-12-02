# Notes

## 2026-12-02T19:49:48+00:00

사용자의 현재 요청에 따라 CLI/Service/Core/Infrastructure 기본 구조를 구성했다. Python 구문, 도움말, CLI 오류 경로 10건, 설정 우선순위, 비밀값 출력 방지, 가짜 서비스의 결과 표시, .env.local Git 제외 검증을 통과했다. 실제 Git 수집·프롬프트·민감정보 처리·AI 호출·결과 검증은 이번 범위 밖이므로 명시적인 미구현 함수로 남겼다. 상세 산출물과 검증 근거는 Task result.md에 기록했다.

- Task: `task-20261120-061500-python-cli-a104f7f5`
- Tags: `architecture`, `validation`
## 2026-12-02T23:32:46+00:00

사용자 제공 Codyssey_api.pdf를 확인해 기존 API_KEY가 Codyssey 가상 키임을 확인했다. 공식 OpenAI Responses 주소로 보낸 초기 401을 접속 주소·프로토콜 오류로 정정했다. Codyssey /v1/chat/completions와 model/messages/temperature/max_tokens 형식으로 변경한 뒤 같은 키로 커밋·PR 실호출 및 출력 규칙 검증이 모두 성공했다. 실제 저장소 대신 합성 diff만 사용했다.

- Task: `task-20261202-231122-git-ai-pr-2b1d61ad`
- Tags: `api`, `validation`
