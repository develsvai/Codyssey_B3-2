# 검증 안내

현재 단계는 계층 구조와 실행 진입점 구성입니다. 기능 구현 시 아래 경계에 맞춰 테스트를 추가합니다.

- CLI: 옵션 해석, 결과 표시, 종료 코드.
- Config: 임시 설정 파일과 가짜 키로 우선순위 및 비밀값 표시 방지 확인.
- Core: 외부 연결 없이 프롬프트·마스킹·길이·섹션 규칙 확인.
- Service: 가짜 GitGateway/AIGateway로 변경 없음·성공·실패·재생성 횟수 확인.
- Infrastructure: 임시 Git 저장소와 HTTP 응답 대역으로 외부 연동 확인.

실제 API Key나 실제 AI 호출을 기본 테스트에 사용하지 않습니다.

## 기본 실행 점검

가상환경 활성화 후 프로젝트 루트에서 실행합니다.

```bash
python -m compileall -q main.py gitgen
python main.py --help
python main.py commit --help
python main.py pr --help
```

아래 명령은 의도된 오류 경로 확인용입니다. 미구현 기능을 성공으로 취급하지 않습니다.

```bash
AI_API_KEY= python main.py commit
AI_API_KEY=smoke-test-placeholder python main.py commit
AI_API_KEY=smoke-test-placeholder python main.py pr
python main.py commit --max-tokens 0
```

예상 종료 코드는 차례대로 1, 3, 3, 2입니다. `smoke-test-placeholder`는 테스트용 문자열이며,
현재 구현에서는 API를 호출하지 않습니다. 실제 연동 구현 후에는 서비스 대역을 사용하세요.

```bash
git check-ignore .env.local
git check-ignore .env.example
```

`.env.local`은 제외되어야 합니다. `.env.example`은 추적 대상이므로 두 번째 명령은
출력 없이 종료 코드 1을 반환하는 것이 정상입니다.
