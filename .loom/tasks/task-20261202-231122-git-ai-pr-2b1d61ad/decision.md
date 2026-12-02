# 구현 결정

- 기존 Job 목표의 후속 작업이므로 완료 Task를 재실행하지 않고 새로운 Task를 추가했습니다.
- 사용자가 직접 나머지 구현을 요청했으므로 foreground 세션을 열고 진행했습니다.
- 스테이징 우선 정책으로 실제 커밋 범위를 설명하도록 했으며, 없을 때만 작업 변경을 수집합니다.
- 변경을 파일별 FileChange로 표현해 diff 경로 문자열을 다시 추측하지 않고 제외·전송 제한을 적용합니다.
- 문자열 절단이나 빈 PR 섹션 보충 대신 최대 한 번의 재생성을 선택했습니다.
- Service는 기존 Protocol을 통해 Git/AI를 사용하고 CLI나 HTTP 세부사항을 알지 않도록 유지했습니다.
- 사용자 제공 Codyssey_api.pdf의 접속 주소, Bearer 인증과 Chat Completions 프로토콜을 적용했습니다.
- Codyssey 호환 계층이 추가 OpenAI 필드를 거절하므로 확인된 model/messages/temperature/max_tokens만 전송합니다.
- 사용자 키는 변경하지 않고 기존 API_KEY 이름과 새 OPENAI_API_KEY 이름을 모두 지원합니다.
- 문서에 기재된 gpt-5.4-mini를 기본 모델로 사용하고 실제 요청으로 정상 동작을 확인했습니다.
- 테스트는 비용 없이 실행되도록 임시 저장소와 가짜 HTTP 응답을 사용하며, 별도로 합성 diff 실호출을 검증했습니다.
