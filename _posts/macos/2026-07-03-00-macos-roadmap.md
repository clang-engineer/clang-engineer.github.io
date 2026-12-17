---
title       : "macOS 로드맵 — 셋업·런처·창 관리의 세 갈래"
description : "macOS 개발환경 글을 시스템 셋업, 런처·생산성, 창 관리·자동화라는 세 독립 축으로 나눈다. 새 Mac에서는 시스템 셋업을 먼저 권장하지만, 세 축을 얕은→깊은 학습 단계로 보지 않는다."
date        : 2026-07-03 17:30:00 +0900
updated     : 2026-10-25 19:00:00 +0900
categories  : [macos, "개요·인덱스"]
tags        : [roadmap, macos, aerospace, hammerspoon, window-manager]
pin         : false
hidden      : false
permalink   : /posts/macos/2026-07-03-macos-roadmap/
---

macOS 개발환경은 OS 설정, 사용자 인터페이스, 자동화, 재현·운영이라는 여러 개념군으로 구성된다. 기존 도구 목록이 아니라 실제 책임과 관계를 기준으로 지도를 그린다.

```text
macOS 개발환경 — 주요 영역
├─ OS·사용자 환경
│  ├─ 시스템 설정 / 보안·권한 / 접근성
│  └─ 패키지·개발 도구 / 인증·Credential
├─ 사용자 인터페이스
│  ├─ App·명령 탐색 / Launcher
│  ├─ Window·Workspace 관리
│  └─ 입력·Shortcut / Automation
├─ 자동화·확장
│  ├─ OS API·Script / Hotkey
│  └─ 반복 작업 / Event 기반 동작
└─ 환경 재현·운영
   ├─ 설정·패키지 관리 → dotfiles 영역과 연결
   └─ 설치 / 업데이트 / 검증·복구

관계: OS 권한·API → Launcher·Window Tool·Automation
      도구 간 Shortcut·제어 책임 충돌을 관리
```

세 갈래는 서로 영향을 주지만 **독립적인 문제축**이다. 새 Mac을 막 받았다면 시스템 셋업부터 하는 것이 자연스럽지만, 이미 환경이 갖춰져 있다면 런처나 창 관리부터 바로 들어가도 된다.

## 개념군별 심화 문서

| 갈래 | 답하는 질문 | 대표 진입점 |
|---|---|---|
| 시스템 셋업 | 새 Mac을 어떻게 재현 가능한 개발환경으로 만들까 | [새 맥 초기 설정](./2022-02-05-new-mac-initial-setup.md) |
| 런처·생산성 | Spotlight·Alfred·Raycast 중 무엇을 어디까지 맡길까 | [생산성 런처 비교](./2025-10-31-productivity-launchers.md) |
| 창 관리·자동화 | Workspace·Window 배치·자동화를 어떤 도구에 맡길까 | [Rectangle 기본](../cheatsheets/2026-07-03-rectangle-app-basics.md) · [AeroSpace 기본](./2026-07-03-aerospace-basics.md) |

새 Mac에서의 **추천 작업 순서**와 세 갈래의 **개념적 관계**는 구분한다.

```text
새 Mac Day-1 추천
System Setup
→ 필요한 Tool 설치
→ 인증·Secret·Identity 복원
→ 시간·시간대·기본 설정 확인
→ 동작 검증
→ 필요하면 Launcher / Window Manager 추가

개념 관계
System Setup   Launcher   Window Management
     │             │             │
     └──── 서로 조합되지만 독립 축 ────┘
```

## 시스템 셋업 — Machine을 개발 가능한 상태로 만든다

이 갈래는 실제 Day-1 작업 순서가 있다. Package와 dotfiles를 설치한 뒤에는 완료했다고 간주하지 말고, 인증·Secret·Identity와 macOS 기본 설정까지 복원됐는지 확인한다. 특히 SSH key 파일명과 SSH config의 `IdentityFile` 경로가 어긋나면 GitHub 인증만 실패할 수 있으므로 Day-1 검증에 포함한다.

시간 설정도 이 단계에서 같이 본다. 자동 시간 동기화와 시간대는 별개이므로, 새 Machine에서는 `time.apple.com` 같은 Network Time Server 사용 여부뿐 아니라 `Asia/Seoul`처럼 실제 사용 지역의 Time Zone이 맞는지도 확인한다. 시간이 맞지 않으면 인증, 빌드 로그, 예약 작업, Git commit 시각을 해석할 때 불필요한 혼란이 생길 수 있다.

GitHub 계정을 여러 개 쓰는 경우에는 두 축을 분리해서 본다.

```text
인증 계정
→ SSH Host alias와 IdentityFile
→ 어떤 GitHub 계정으로 push/pull 할 것인가

Commit Identity
→ Git user.name / user.email
→ commit 작성자가 누구로 남을 것인가
```

새 Mac 복원에서는 SSH alias가 동작하는지 확인한 뒤, workspace별 `includeIf`로 commit email이 올바르게 바뀌는지까지 검증한다.

| 글 | 핵심 |
|---|---|
| [새 맥 초기 설정 — 셋업 순서](./2022-02-05-new-mac-initial-setup.md) | 시스템 설정 → Homebrew → dotfiles → Git 인증·Identity로 이어지는 Runbook |
| [macOS 시스템 설정](./2026-07-03-macos-system-settings.md) | 입력·Trackpad·Mission Control·날짜와 시간·Terminal·Accessibility 등 OS 자체 설정 |
| [macOS CLI 개발 도구 모음](./2026-07-03-macos-cli-toolkit-brewfile.md) | bat·eza·fd·ripgrep·fzf·lazygit 등 CLI Tool의 역할 지도 |
| [새 맥에 더 얹을 보조 유틸](./2026-07-03-macos-extra-utilities.md) | Menu Bar·Monitoring·Screenshot·Display·Terminal 등 선택적 Utility |

Package 목록과 설정 파일을 **재현 가능한 상태로 관리하는 정본**은 macOS Roadmap이 아니다.

```text
macOS Roadmap
→ 새 Machine에서 무엇을 어떤 순서로 준비할지

dotfiles Roadmap
→ 설정·Package·Machine별 차이를 어떻게 코드로 재현할지
```

환경 재현을 깊게 보면 [dotfiles 로드맵](../shell/2026-07-08-00-dotfiles-roadmap.md)으로 넘어간다.


## 런처·생산성 — 무엇을 빠르게 호출할 것인가

| 글 | 핵심 |
|---|---|
| [Spotlight vs Alfred vs Raycast — 생산성 런처 비교](./2025-10-31-productivity-launchers.md) | Search·Action·확장 모델·Clipboard·Sync·비용이라는 공통 비교축으로 선택 |
| [Raycast를 검색 계층으로 한정하기](./2026-07-03-raycast-search-layer-role.md) | AeroSpace·Hammerspoon과 기능이 겹치지 않게 Search/Command Entry 역할로 한정 |

여기서 중요한 것은 "Raycast가 더 고급"이 아니라 **역할 경계**다.

```text
검색·명령 진입
→ Spotlight / Alfred / Raycast

Workspace 관리의 한 선택지
→ AeroSpace

Window 배치·자동화의 한 선택지
→ Hammerspoon / Rectangle 등
```

Raycast의 Window Management 기능을 쓸 수도 있지만, 여러 도구를 함께 쓸 경우 한 기능의 Owner를 하나로 정해야 Shortcut 충돌과 설정 중복이 줄어든다.

## 창 관리·자동화 — 공간과 배치를 분리한다

창 관리 갈래에서는 먼저 두 질문을 분리한다.

```text
어느 작업 공간에 둘까?
→ Workspace Management

현재 화면 안에서 어디에 배치할까?
→ Window Layout / Automation
```

이 블로그의 주 조합은 다음과 같다.

| 책임 | 도구 |
|---|---|
| 가장 쉬운 GUI Window Split | Rectangle |
| Workspace·Focus·이동 | AeroSpace |
| 정밀 Window 배치·Automation·Overlay | Hammerspoon |
| 여러 Workspace에 흩어진 특정 Window 탐색 | AltTab |

### 3-1. 가장 쉬운 출발점

| 글 | 핵심 |
|---|---|
| [Rectangle.app 기본](../cheatsheets/2026-07-03-rectangle-app-basics.md) | GUI와 Shortcut으로 Window Split을 먼저 익힘 |

Rectangle은 필수 선행지식이 아니라 **창 배치 요구를 가장 낮은 진입 비용으로 경험하는 선택지**다.

### 3-2. Workspace와 자동화 도구를 각각 이해한다

| 글 | 핵심 |
|---|---|
| [AeroSpace 기본](./2026-07-03-aerospace-basics.md) | Workspace·Focus·Move·`on-window-detected` 등 공간 관리 |
| [AeroSpace 서비스 모드](./2026-07-14-aerospace-service-mode.md) | 기본 사용 위에 서비스 모드의 역할과 설계 철학을 Zoom-in |
| [Hammerspoon 기본](../cheatsheets/2026-07-03-hammerspoon-basics.md) | `init.lua`, `hs.*` API, Hotkey, IPC, Module 구조로 macOS Automation |

AeroSpace와 Hammerspoon은 경쟁 도구로만 보지 않는다.

```text
AeroSpace
→ Workspace / Tiling state

Hammerspoon
→ macOS Automation / Window Geometry / UI

필요할 때
→ 느슨하게 연동
```

### 3-3. 두 축이 실제 Workflow에서 만나는 지점

| 글 | 핵심 |
|---|---|
| [AeroSpace + Hammerspoon 창 재정렬](./2026-07-03-aerospace-hammerspoon-window-reflow.md) | Workspace 상태와 화면 배치 Automation을 연결 |
| [Rectangle.app을 Hammerspoon으로 대체하기](./2026-07-03-hammerspoon-window-tiling-rectangle.md) | GUI Window Split을 직접 Automation Code로 옮김 |
| [AeroSpace Workspace 정보 Overlay](./2026-07-03-aerospace-workspace-overlay.md) | 현재 Workspace 정보를 Hammerspoon UI로 표시 |
| [AltTab Window Switcher](./2026-07-03-alttab-window-switcher.md) | App 전환과 Window 전환의 차이를 보완 |

이 네 글은 모든 사용자가 순서대로 읽어야 하는 단계가 아니다. **현재 불편의 종류에 따라 들어가는 Zoom-in**이다.

```text
Workspace 전환 후 Window 위치가 흐트러진다
→ Reflow

Rectangle 기능을 Code로 통합하고 싶다
→ Hammerspoon Window Tiling

현재 Workspace가 헷갈린다
→ Overlay

특정 Window를 바로 찾고 싶다
→ AltTab
```


## 다른 Roadmap과의 경계

```text
macOS 자체 설정·Productivity Surface
→ 현재 Roadmap

설정과 Package를 Machine 간 재현
→ dotfiles Roadmap

Terminal / TTY / PTY 내부 원리
→ Terminal Roadmap

Shell Script와 Process·Job
→ Shell Roadmap

키보드 Firmware·OS Key Remap
→ Keyboard Roadmap
```

- [dotfiles 로드맵](../shell/2026-07-08-00-dotfiles-roadmap.md)
- [Terminal 로드맵](../terminal/2026-09-05-00-terminal-roadmap.md)
- [셸 로드맵](../shell/2026-07-03-00-shell-roadmap.md)
- [키보드 로드맵](../keyboard/2026-07-03-00-keyboard-roadmap.md)

## 필요할 때 더 살펴보기

```text
새 Mac을 받았다
→ 새 맥 초기 설정
→ macOS 시스템 설정
→ 환경 재현은 dotfiles Roadmap

App·명령을 더 빨리 찾고 실행하고 싶다
→ 생산성 런처 비교
→ 필요하면 Raycast 역할 한정

창 배치가 불편하다
→ Rectangle
또는
→ AeroSpace / Hammerspoon 중 필요한 책임부터

AeroSpace와 Hammerspoon을 이미 쓴다
→ 현재 문제에 따라 Reflow / Tiling / Overlay / AltTab로 Zoom-in
```

> **시스템 셋업, 런처, 창 관리는 하나의 얕은→깊은 사다리가 아니다. 새 Mac에서는 셋업을 먼저 할 뿐, 이후에는 독립된 문제축에서 필요한 문서로 바로 들어간다.**
