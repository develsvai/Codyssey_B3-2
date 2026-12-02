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
- Task count: `2`

## Task

- Title: Git 변경 수집부터 AI 커밋·PR 생성과 검증까지 구현
- Description: 사용자가 나머지 기능 구현을 직접 요청했다. 기존 CLI/Service/Core/Infrastructure 구조에서 미구현 함수를 연결하고 과제 필수 동작과 오류 처리를 완성한다.
- Expected output: 동작하는 commit/pr CLI, Git 수집·민감정보 처리·프롬프트·AI API·출력 검증 구현, 자동 테스트와 README
- Done condition: 키 누락과 변경 없음 처리, 커밋 제목과 PR 제목·본문 출력, 필수 길이·섹션·불릿 검사, CLI 파라미터 전달, 민감정보 처리, API 오류 처리와 호출 횟수 제한이 검증된다.
- In scope: 기존 계층의 기능 구현, API 제공자 설정, Git status/diff 수집, 안전 모드, 프롬프트와 결과 검증, 제한된 재생성, 테스트 및 사용 가이드
- Out of scope: 원격 push와 GitHub PR 자동 생성, 보너스 기능, 기존 사용자 .env.local 및 평가 문서 수정
- Validation hint: 임시 Git 저장소 통합 테스트, 가짜 AI와 로컬 HTTP 응답으로 성공·실패·호출 제한 검증, 실제 키 없는 CLI 스모크, Python 구문과 Loom metadata 검증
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

## 2026-12-02T19:49:48+00:00

사용자의 현재 요청에 따라 CLI/Service/Core/Infrastructure 기본 구조를 구성했다. Python 구문, 도움말, CLI 오류 경로 10건, 설정 우선순위, 비밀값 출력 방지, 가짜 서비스의 결과 표시, .env.local Git 제외 검증을 통과했다. 실제 Git 수집·프롬프트·민감정보 처리·AI 호출·결과 검증은 이번 범위 밖이므로 명시적인 미구현 함수로 남겼다. 상세 산출물과 검증 근거는 Task result.md에 기록했다.

- Task: `task-20261120-061500-python-cli-a104f7f5`
- Tags: `architecture`, `validation`

## Context References

No explicit context references recorded for this job.

## Required Documents and Memory

No task-level required docs or memory refs recorded.

## Verified Team Policies

No verified Team Policy Snapshot is active.

## Active Workflow Memory

No active workflow memory recorded.
