# Context

## Loom 코드 계약

아래 항목은 Loom 코드에 고정된 runtime 동작 계약입니다. 관련 흐름을 바꾸기 전 `loom contract show <id>`로 확인합니다.

- `task-execution`: Task 실행 전 prompt/context/previous-results에 들어가는 입력 경계입니다. 명령: `loom contract show task-execution`. Source: `loom/application/context_pack.py`, `loom/application/team_policy.py`
- `done-guardrail`: Task를 DONE으로 인정하기 전에 필요한 산출물과 상태 전이를 검증하는 계약입니다. 명령: `loom contract show done-guardrail`. Source: `loom/application/services.py`

## Project Memory

# Codyssey_B3-2

Loom 프로젝트 메모리 루트입니다.

이 파일은 `loom init`으로 생성되며 `loom analyze-repo`로 보강할 수 있습니다.

## Workspace Policy

- Output language: `ko`
- Agent provider: `claude`
- Agent model: `adapter-default`
- Reasoning effort: `high`
- Required branch: `develop`
- Dirty branch switch: `blocked`
- Commit policy: `manual`
- Include `.loom` metadata in Git: `yes`
- Read-only parallel execution: `allowed`
- Validation environment: `auto`
- Previous Task result limit: `2`
- Workspace required docs: -
- Loom fixed guardrails and verified Team required policies take precedence over this Workspace Policy.

## Job

- Title: AI 커밋·PR 초안 생성 CLI 개발
- Goal: 미션 요구사항에 맞는 Python CLI의 기반을 마련하고 Git 변경 수집, AI API 연동, 결과 검증 기능을 단계적으로 개발한다.
- Branch: develop
- Task count: `1`

## Task

- Title: Python CLI 기본 구조와 환경설정 구성
- Description: 사용자 요청: 오케 기본 구조만 잡아봐. 앞서 제안한 모듈 분리 구조, CLI 진입점, 환경변수 로딩과 사용 안내를 구성한다.
- Expected output: main.py, gitgen 패키지, 의존성 파일, .env.example, .gitignore, README.md, tests 안내
- Done condition: commit/pr 도움말과 미구현 안내가 실행되고, 기존 .env.local은 보존 및 Git 제외되며, 기능 모듈은 명확한 미구현 함수 틀을 제공한다.
- In scope: 파일 구조, CLI 옵션 파싱, 설정 로딩, 비밀값 숨김, 모듈별 함수 틀, 설치 및 현재 구현 범위 문서화, 스모크 검증
- Out of scope: 실제 Git diff 수집, 프롬프트 생성, 민감정보 필터 구현, AI API 호출, 결과 생성 및 검증 로직, 원격 push 및 PR 생성
- Validation hint: Python 구문 컴파일, main.py와 commit/pr 도움말 실행, 미구현 종료 코드 확인, 설정 로딩 및 환경변수 우선순위 확인, git check-ignore로 .env.local 제외 확인
- Required docs: -
- Memory refs: -
- Document outputs: -
- Document output exceptions: `README.md`
- Source proposal: `-`
- Status: PENDING
- Assigned agent: codex

## Advisor Source Prompt

No Advisor source prompt recorded for this Task.

## Inclusion Policy

- Mandatory execution files: `prompt.md`, `context.md`, and `previous-results.md`.
- Always included: project memory, current Job/Task metadata, and Job notes.
- Previous results: up to the latest 2 recorded results from earlier Tasks in this Job.
- Job context refs: explicit Job-scoped references selected by the controlling agent or user.
- Task required docs: mandatory Task-scoped documents; missing refs block validation and execution.
- Task memory refs: mandatory Task-scoped workflow memory references; missing or non-memory refs block validation and execution.
- Repository documents, validation documents, and skill rules: included only through explicit Job context refs, Task required docs, or Task memory refs.
- Verified Team Policy Snapshot: included before Active Memory; required policy cannot be overridden by lower-priority context.
- Active workflow memory with an `always` category is included automatically while its status is `ACTIVE`.
- `task_selected` and `reference_only` memory is included only through explicit Task memory refs.
- Consumed proposals, rejected proposals, resolved memory, superseded memory, and archived memory are excluded.
- Unreferenced repository files and results from other Jobs are not included.
- `AGENTS.md` and `CLAUDE.md` remain session-level controlling-agent entrypoints and are not treated as task context artifacts by default.

## Job Notes

# Notes

## Context References

No explicit context references recorded for this job.

## Required Documents and Memory

No task-level required docs or memory refs recorded.

## Verified Team Policies

No verified Team Policy Snapshot is active.

## Active Workflow Memory

No active workflow memory recorded.
