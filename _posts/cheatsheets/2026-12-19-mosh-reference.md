---
title: "Mosh — SSH 부트스트랩과 UDP 기반 원격 터미널"
description: "SSH 부트스트랩과 UDP 기반 원격 터미널"
date: "2026-12-19 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["mosh"]
permalink: "/reference/tools/mosh/"
render_with_liquid: false
---

Mosh는 모바일·불안정한 네트워크에서 대화형 원격 터미널을 유지하는 도구다. SSH 파일 전송이나 일반 포트 포워딩 전체를 대체하지 않는다.

## 작동 모델

```text
mosh client ── SSH 인증/부트스트랩 ──→ 원격 mosh-server 시작
     │                                       │
     └════ 암호화 UDP 상태 동기화 ══════════════┘
         로컬 화면 예측 / 네트워크 변경에도 세션 유지
```

SSH는 최초 접속과 서버 실행에 사용된다. 이후 터미널 상태 전송에는 Mosh 프로토콜이 사용되며 서버 UDP 포트 접근이 필요하다.

## 실행

| 작업 | 명령 |
|---|---|
| 기본 로그인 | `mosh user@host` |
| SSH 포트 지정 | `mosh --ssh="ssh -p 2222" user@host` |
| UDP 포트 지정 | `mosh -p 60001 user@host` |
| 서버 실행 파일 지정 | `mosh --server=/path/to/mosh-server user@host` |
| 로컬 입력 예측 끄기 | `mosh --predict=never user@host` |

양쪽에 Mosh가 설치되어 있어야 한다. 기본 서버 포트는 60000–61000 UDP 범위에서 선택된다. 접속이 되지 않으면 SSH 인증부터 확인하고, 그 다음 선택한 UDP 포트에 대한 접근을 확인한다. 필요 이상의 외부 포트 전체 개방은 피한다.

## 세션과 작업 지속성

Mosh는 네트워크 변경에도 대화형 연결을 이어가는 데 초점이 있고, tmux는 서버 내부의 터미널 작업을 클라이언트에서 분리한다.

```text
모바일 SSH Client → Tailscale 등 IP 접속 경로 → Mosh → 원격 tmux → Shell
```

Mosh의 화면 상태 동기화와 SSH 로그 스크롤 처리 방식은 다르며 모바일 앱의 구현에 따라 차이가 있다. 이전 출력 탐색은 [tmux](2026-12-18-tmux-reference.md) Copy Mode도 활용할 수 있다. [SSH](2026-12-18-ssh-reference.md) 및 [Tailscale](2026-12-19-tailscale-reference.md)을 함께 참고한다.

## 공식 문서

- [Mosh 공식 사이트](https://mosh.org/)
