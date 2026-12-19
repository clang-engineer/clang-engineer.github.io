---
title: "WireGuard — 피어·키·가상 인터페이스와 터널 연결"
description: "피어·키·가상 인터페이스와 터널 연결"
date: "2026-12-19 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["wireguard"]
permalink: "/reference/tools/wireguard/"
render_with_liquid: false
---

WireGuard는 IP 패킷을 암호화된 UDP 터널로 보낸다. 중앙 관리 서버나 기기 발견 기능을 기본으로 제공하는 제품은 아니다.

## 작동 모델

```text
앱 → OS 라우팅 → WireGuard 인터페이스
                         │ 목적지 IP에 맞는 AllowedIPs 선택
                         ▼
                  Peer 공개키 / 현재 Endpoint
                         │ 암호화·UDP 전송
                         ▼
                  상대 WireGuard 인터페이스
                         │ 인증·복호화·출발지 AllowedIPs 검증
                         ▼
                     상대 OS / 앱
```

| 항목 | 역할 |
|---|---|
| PrivateKey | 자신의 신원 증명; 공유하지 않음 |
| PublicKey | 상대 피어의 공개키 |
| AllowedIPs | 송신 시 피어 선택, 수신 시 허용 출발지 검증 |
| Endpoint | 상대에게 암호화 UDP를 보낼 주소·포트 |
| PersistentKeepalive | NAT 매핑 유지를 위한 선택적 주기 전송 |
| Address | wg-quick이 인터페이스에 할당할 IP |

OS 라우팅과 WireGuard 피어 선택은 별개다. `wg-quick`은 인터페이스 주소와 라우팅도 구성하는 편의 도구다.

## 설정의 구조

```ini
[Interface]
Address = 10.50.0.2/32
PrivateKey = <local_private_key>

[Peer]
PublicKey = <hub_public_key>
AllowedIPs = 10.50.0.0/24
Endpoint = vpn.example.com:51820
PersistentKeepalive = 25
```

허브는 별도로 이 클라이언트의 공개키와 해당 클라이언트의 가상 IP를 피어에 등록해야 한다. 예시 대역은 실제 내부망과 충돌하지 않게 선택한다. 전체 트래픽을 터널로 보낼 때는 기본 경로와 DNS, 상대 게이트웨이의 전달 설정까지 고려한다.

## 실행과 진단

| 목적 | 명령 |
|---|---|
| 키 생성 | `umask 077; wg genkey > private.key` |
| 공개키 생성 | `wg pubkey < private.key > public.key` |
| 설정으로 연결 | `sudo wg-quick up wg0` |
| 피어·핸드셰이크 확인 | `sudo wg show` |
| 연결 해제 | `sudo wg-quick down wg0` |

핸드셰이크가 없으면 Endpoint·UDP 방화벽·키를, 핸드셰이크 후 통신이 안 되면 AllowedIPs·OS 라우팅·방화벽·포워딩을 확인한다. 개인키가 포함된 설정은 Git이나 로그에 남기지 않는다. OS마다 인터페이스 관리 방식이 다르다.

기기 등록과 NAT 통과까지 관리하는 [Tailscale](2026-12-19-tailscale-reference.md), 기술과 제품 간 관계는 [VPN 생태계](../network/2026-12-12-vpn-ecosystem.md)를 참고한다.

## 공식 문서

- [WireGuard Quick Start](https://www.wireguard.com/quickstart/)
- [WireGuard 개요](https://www.wireguard.com/)
