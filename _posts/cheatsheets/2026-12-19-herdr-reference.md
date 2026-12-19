---
title: "Herdr — 에이전트 상태·워크스페이스와 세션 지속"
description: "에이전트 상태·워크스페이스와 세션 지속"
date: "2026-12-19 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["herdr"]
permalink: "/reference/tools/herdr/"
render_with_liquid: false
---

Herdr는 여러 코딩 에이전트를 동일한 터미널 환경에서 실행하고 상태를 한눈에 탐색할 수 있도록 구성한 멀티플렉서다.

## 작동 모델

```text
Terminal → Herdr Client ── attach / detach ── Background Server
                                                └─ Workspace
                                                    └─ Tab
                                                        └─ Pane → Shell / Agent
                                                                    │
                     Sidebar (요약 상태·탐색) ←─── 에이전트 상태 관찰 ─┘
```

세션 서버와 화면의 클라이언트는 분리되므로 클라이언트를 분리해도 서버와 실행 중인 프로그램은 유지된다. 에이전트 상태 화면은 실행 상태를 요약할 뿐 모델이 수행한 작업의 정확성을 보장하지 않는다.

## 기본 조작

| 목적 | 기본 예 |
|---|---|
| 시작·기존 기본 세션 접속 | `herdr` |
| Workspace 생성 | `Ctrl+b` 뒤 `Shift+n` |
| Pane 분할 | `Ctrl+b` 뒤 `v` 또는 `-` |
| Tab 생성 | `Ctrl+b` 뒤 `c` |
| Workspace 전환 | `Ctrl+b` 뒤 `w` |
| 클라이언트 분리 | `Ctrl+b` 뒤 `q` |
| 명명된 세션 목록 | `herdr session list` |
| 명명된 세션 접속 | `herdr session attach work` |

위 키는 공식 Quick Start의 기본 예다. 설치 버전·사용자 키맵에 따라 다를 수 있다. `herdr --help`와 공식 Keyboard/CLI Reference를 기준으로 확인한다.

## 작업 흐름

프로젝트별 Workspace를 만들고 Pane에서 실제 Codex CLI 또는 다른 에이전트를 실행한다. 사이드바로 상태를 확인하고, 해당 Pane으로 이동해 에이전트의 출력과 승인 요청을 검토한다. 서버를 종료하는 것과 클라이언트 분리는 다르므로 종료할 세션과 작업을 확인한다.

## 생태계

| 유형 | 자료 | 역할 |
|---|---|---|
| 확장 | [Herdr plugins](https://herdr.dev/docs/plugins/) | 플러그인과 상태·작업 통합 |
| 자동화 | [Herdr CLI/API 문서](https://herdr.dev/docs/) | 세션 및 Pane 제어 인터페이스 |

[tmux](2026-12-18-tmux-reference.md)의 세션·Pane 관리와 목적이 겹치지만 Herdr는 에이전트 작업 상태 탐색에 집중한다. [Zellij](2026-12-19-zellij-reference.md)는 레이아웃·모드·플러그인 중심의 다른 멀티플렉서다.

## 공식 문서

- [Herdr Quick Start](https://herdr.dev/docs/quick-start/)
- [Herdr Docs](https://herdr.dev/docs/)
