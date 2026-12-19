---
title: "Zellij — 세션·레이아웃·모드와 터미널 작업 관리"
description: "세션·레이아웃·모드와 터미널 작업 관리"
date: "2026-12-19 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["zellij"]
permalink: "/reference/tools/zellij/"
render_with_liquid: false
---

Zellij는 터미널 작업을 세션으로 유지하며 화면 배치, 키 모드, 레이아웃 선언과 플러그인을 제공한다.

## 작동 모델

```text
Terminal → Zellij Client ── attach ── Session Server
                                          └─ Tab
                                             ├─ Pane → PTY / 프로그램
                                             └─ Pane → PTY / 프로그램

Layout (KDL) → Tab / Pane 초기 배치·명령
Key Mode     → 입력 키가 프로그램 또는 화면 제어에 전달
Plugin       → 추가 탐색·작업 UI
```

레이아웃은 화면의 선언 구조, 세션은 실제 실행 중인 작업이다. 세션 복원 기능이 종료된 모든 프로세스의 실행 상태까지 그대로 되살리는 것은 아니다.

## 세션과 화면

| 작업 | 명령 / 기본 흐름 |
|---|---|
| 새 세션 시작 | `zellij` |
| 명명된 세션 생성 | `zellij --session work` |
| 실행 중 세션 조회 | `zellij list-sessions` |
| 기존 세션 접속 | `zellij attach work` |
| 명시적 레이아웃 | `zellij --layout layout.kdl` |
| 키 모드 | 화면에 표시되는 Pane / Tab / Session 모드 안내 참조 |

```kdl
layout {
    tab {
        pane split_direction="vertical" {
            pane
            pane
        }
    }
}
```

실제 사용자 키맵과 모드 설정에 따라 단축키는 달라질 수 있다. 세션을 분리하는 동작과 종료하는 동작을 구분한다.

## 역할과 확장

Zellij의 Layout은 작업 시작 시 화면의 구조를 재현하는 수단이고 WASM 기반 플러그인은 탐색 UI 등 기능을 확장한다. [공식 User Guide](https://zellij.dev/documentation/)에서 Layouts·Keybindings·Plugins 항목을 이어서 확인한다. [tmux](2026-12-18-tmux-reference.md) 및 [Herdr](2026-12-19-herdr-reference.md)와 관리 단위 및 조작 흐름을 비교하면 선택 기준을 세우기 쉽다.

## 공식 문서

- [Zellij User Guide](https://zellij.dev/documentation/)
- [Zellij CLI Commands](https://zellij.dev/documentation/commands)
