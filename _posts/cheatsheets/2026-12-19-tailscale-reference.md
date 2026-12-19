---
title: "Tailscale — 기기 등록·직접 연결·라우팅과 진단"
description: "기기 등록·직접 연결·라우팅과 진단"
date: "2026-12-19 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["tailscale"]
permalink: "/reference/tools/tailscale/"
render_with_liquid: false
---

Tailscale은 WireGuard 기반 암호화 통신에 기기 인증, 피어 정보 배포, 접근 정책과 NAT 통과를 결합한 사설 네트워크다.

## 작동 모델

```text
기기 A ── 등록·키·정책 ── 제어 서버 ── 등록·키·정책 ── 기기 B
   │                                                      │
   ├══════════ WireGuard 직접 암호화 연결 ═══════════════════┤
   └───────── 직접 연결 어려울 때 릴레이 경유 ───────────────┘
```

제어 서버는 피어 정보와 정책을 조정한다. 데이터가 언제나 중앙 서버를 지나가는 구조는 아니다. 직접 연결 실패 시 릴레이 등이 사용될 수 있다.

## 기본 연결과 확인

| 작업 | 명령 |
|---|---|
| 연결·등록 | `tailscale up` |
| 기기 및 연결 상태 | `tailscale status` |
| 자기 Tailscale IP | `tailscale ip -4` |
| 상대까지 경로 진단 | `tailscale ping <peer>` |
| 네트워크 상태 진단 | `tailscale netcheck` |
| 연결 해제 | `tailscale down` |
| 계정 연결 종료 | `tailscale logout` |

`ping` 결과에 직접 경로인지 릴레이 경유인지 표시되는지 확인한다. CLI 실행 위치와 권한은 설치 방식에 따라 다르다.

## 어떤 트래픽을 터널로 보낼까?

```text
기기 직접 연결 : A → 상대 Tailnet IP → B
Subnet Router  : A → Router → Router 뒤 LAN의 지정 대역
Exit Node      : A → Exit Node → 일반 인터넷
```

| 기능 | 대표 명령 |
|---|---|
| 서브넷 경로 광고 | `tailscale set --advertise-routes=192.168.50.0/24` |
| 광고된 경로 사용 | `tailscale set --accept-routes=true` |
| Exit Node 광고 | `tailscale set --advertise-exit-node` |
| Exit Node 사용 | `tailscale set --exit-node=<peer>` |

라우터의 OS 포워딩, 관리자 승인, 접근 정책, 플랫폼별 지원 여부를 확인해야 한다. 기존 설정을 살린 채 특정 옵션을 바꾸려면 `tailscale set`을 우선한다.

SSH와 Tailscale SSH는 별개의 인증 구성이다. 일반 SSH를 Tailscale IP로 사용하는 경우 기존 SSH 서버와 키가 필요하다. 같은 Tailnet이라도 LAN 멀티캐스트가 그대로 전달되는 것은 아니다. [LocalSend](2026-12-18-localsend-reference.md) 참고.

[WireGuard](2026-12-19-wireguard-reference.md)는 터널 기술, [VPN 생태계](../network/2026-12-12-vpn-ecosystem.md)는 제품 간 관계를 담당한다.

## 공식 문서

- [Tailscale CLI](https://tailscale.com/docs/reference/tailscale-cli)
- [Tailscale Docs](https://tailscale.com/docs/)
