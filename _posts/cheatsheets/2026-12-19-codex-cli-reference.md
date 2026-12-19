---
title: "Codex CLI — 세션·도구 호출·권한과 작업 재개"
description: "세션·도구 호출·권한과 작업 재개"
date: "2026-12-19 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["codex-cli"]
permalink: "/reference/tools/codex-cli/"
render_with_liquid: false
---

Codex CLI는 저장소를 문맥으로 삼아 코드를 읽고 수정하고 명령을 실행하는 에이전트 실행 환경이다.

## 작동 모델

```text
작업 디렉터리 + 요청 + AGENTS.md / 설정
                        │
                        ▼
             Codex Session → Model 판단
                 ▲              │ 도구 호출 제안
                 │              ▼
                 └──── 결과 ← 권한 정책 / Sandbox
                                 │
                          파일·명령·MCP 등
```

모델은 다음 동작을 선택하고 CLI는 세션, 도구 실행, 권한 적용을 담당한다. Sandbox는 실행 가능한 범위를, 승인 정책은 추가 권한이 필요한 상황을 어떻게 처리할지를 제어한다.

## 대표 실행 방식

| 작업 | 명령 |
|---|---|
| 대화형 시작 | `codex` 또는 `codex "요청"` |
| 읽기 위주 조사 | `codex --sandbox read-only "저장소 구조를 설명해"` |
| 비대화형 작업 | `codex exec "변경하지 말고 테스트 구성을 조사해"` |
| 이전 세션 이어가기 | `codex resume` |
| 지원 옵션 확인 | `codex --help`, `codex exec --help` |

비대화형 실행은 사람의 확인 없이 실행될 수 있으므로 작업 디렉터리와 권한을 명시적으로 제한한다. 로그인 또는 API 인증 방식은 설치 버전과 계정 조건을 확인한다.

## 설정과 확장

- `AGENTS.md`: 저장소나 경로별 작업 지침.
- 사용자 설정: 일반적으로 `~/.codex/config.toml`에서 모델·권한·외부 연결 등을 구성.
- Skills: 반복 작업을 위한 지침과 필요한 자료·스크립트 묶음.
- MCP: 외부 도구 및 리소스 연결.
- 세션: 대화와 도구 결과의 맥락을 유지하고 재개.

대화의 `/help` 등 현재 CLI가 안내하는 명령을 기준으로 기능을 발견한다. 계정 토큰과 비밀키는 설정 예제·Git 저장소에 넣지 않는다.

[코딩 에이전트 보조 도구](2026-12-18-coding-agent-tools-reference.md)와 [AI 개발 지도](../ai/2026-07-03-ai-development-map.md)는 CLI 외부 생태계와 책임 분담을 다룬다.

## 공식 문서

- [Codex CLI 명령 레퍼런스](https://developers.openai.com/codex/cli/reference/)
- [Codex 공식 저장소](https://github.com/openai/codex)
