---
title: "VPN 기술과 도구 생태계"
description: "VPN 프로토콜, 설정 관리 도구, Mesh VPN과 자체 호스팅 제어 서버의 관계"
date: 2026-12-12 18:00:00 +0900
updated: 2026-12-14
categories: [network]
tags: [vpn, wireguard, tailscale, headscale, mesh-vpn]
---

VPN 도구를 선택할 때는 통신 프로토콜과 네트워크 관리 기능을 구분해야 한다. 같은 WireGuard를 사용하더라도 설정 관리 UI와 Mesh VPN의 역할은 다르다.

## 1. 전체 생태계

```text
VPN
├─ IPsec 구현체 → strongSwan / Libreswan
├─ TLS 기반 VPN → OpenVPN
├─ WireGuard (암호화 IP 터널)
│  ├─ 설정·관리 UI → wg-easy / WGDashboard / wg-portal
│  ├─ Mesh VPN → Tailscale / NetBird / Netmaker / innernet
│  │              Tailscale의 대체 제어 서버: Headscale
│  └─ 접근 관리 → Firezone / Defguard
└─ 독자 오버레이 → ZeroTier / Nebula / EasyTier
```

분류는 대표 역할 기준이며 제품 기능은 서로 겹칠 수 있다. 프로토콜의 현대적 발전은 [현대 네트워크 프로토콜](2026-12-12-modern-network-protocols.md)을 참고한다.

## 2. WireGuard 설정 관리와 Mesh VPN

| 역할 | 대표 프로젝트 | 해결하는 문제 |
|---|---|---|
| IPsec 구현 | [strongSwan](https://github.com/strongswan/strongswan), [Libreswan](https://github.com/libreswan/libreswan) | IPsec 연결과 키 협상 |
| TLS 기반 VPN | [OpenVPN](https://github.com/OpenVPN/openvpn) | 원격 접속과 암호화 터널 |
| WireGuard 설정 관리 | [wg-easy](https://github.com/wg-easy/wg-easy), [WGDashboard](https://github.com/WGDashboard/WGDashboard), [wg-portal](https://github.com/h44z/wg-portal) | 피어 설정·배포·상태 관리 |
| Mesh VPN | [Tailscale](https://github.com/tailscale/tailscale), [NetBird](https://github.com/netbirdio/netbird), [Netmaker](https://github.com/gravitl/netmaker), [innernet](https://github.com/tonarino/innernet) | 네트워크 구성과 피어 관리 |
| 보안 접근 관리 | [Firezone](https://github.com/firezone/firezone), [Defguard](https://github.com/DefGuard/defguard) | 사용자·리소스 접근 정책 |

WireGuard 자체는 공개키와 피어 설정을 바탕으로 IP 패킷을 암호화한다. 관리 UI는 이러한 설정을 편하게 만들고, Mesh VPN은 피어 발견과 연결 조율까지 자동화하는 방향으로 발전했다. 자동 NAT 통과와 중계 지원 범위는 제품마다 다르다.

### WireGuard 설정에서 터널 주소와 Endpoint 읽기

공용 인터넷에서 UDP로 도달 가능한 게이트웨이에 NAT 뒤 노트북이 먼저 연결하는 `wg-quick` 설정 예다. 주소와 키 자리표시자는 문서용이다. 각 기기의 개인키는 해당 기기에만 둔다.

```ini
# 게이트웨이 wg0.conf
[Interface]
Address = 192.0.2.1/24
PrivateKey = <gateway-private-key>
ListenPort = 51820

[Peer]
PublicKey = <laptop-public-key>
AllowedIPs = 192.0.2.2/32
```

```ini
# 노트북 wg0.conf
[Interface]
Address = 192.0.2.2/24
PrivateKey = <laptop-private-key>

[Peer]
PublicKey = <gateway-public-key>
AllowedIPs = 192.0.2.1/32
Endpoint = 198.51.100.20:51820
PersistentKeepalive = 25
```

`Address`는 터널 인터페이스의 IP이고 `Endpoint`는 암호화된 UDP 패킷을 보낼 외부 IP 또는 호스트 이름과 포트다. `AllowedIPs`는 송신 시 터널 안의 목적지 IP로 피어를 고르고, 수신 시 해당 피어가 사용할 수 있는 내부 출발지 IP를 제한한다. 예시는 두 터널 IP 사이의 통신만 설정한다. 게이트웨이 뒤 서브넷까지 연결하려면 그 서브넷을 노트북 쪽 `AllowedIPs`에 포함하고 게이트웨이의 IP 포워딩·방화벽 정책과 내부망의 반환 경로도 구성한다.

노트북이 설정된 Endpoint로 먼저 패킷을 보내면 게이트웨이는 인증된 패킷의 출발지 IP·UDP 포트에서 노트북의 Endpoint를 학습한다. 그래서 이 구성에서는 게이트웨이의 피어 항목에 노트북 Endpoint를 미리 지정하지 않는다. 게이트웨이가 공유기 뒤에 있다면 공유기 외부에서 도달 가능한 주소와 WireGuard 수신 포트로의 UDP 전달 매핑이 필요하다.

`PersistentKeepalive = 25`는 유휴 중에도 피어에 주기적으로 빈 인증 패킷을 보내 NAT·상태 기반 방화벽의 매핑을 유지하는 설정이다. NAT 뒤 기기가 한동안 송신하지 않아도 상대의 패킷을 받아야 할 때 그 기기에 설정한다. 25초는 일반적인 예시 값이고 기본값은 꺼짐이다. 초기 UDP 경로 확보는 별개다. 양쪽이 인바운드 도달이 어려운 NAT 뒤에 있다면 피어 간 연결 조율이나 중계가 필요할 수 있다. [WireGuard Quick Start](https://www.wireguard.com/quickstart/), [wg(8) 설정 레퍼런스](https://man7.org/linux/man-pages/man8/wg.8.html).

## 3. Tailscale과 Headscale

```text
기기 A ── 등록·피어 정보 ── 제어 서버 ── 등록·피어 정보 ── 기기 B
                              ├─ Tailscale 관리형 서비스
                              └─ Headscale 자체 호스팅 (대안)

기기 A ═══════════════ WireGuard 직접 연결 ═══════════════ 기기 B
       └────────────── 직접 연결 실패 시 중계 ──────────────┘
```

[Headscale](https://github.com/juanfont/headscale)은 독립 커뮤니티가 개발한 Tailscale 호환 제어 서버다. 기존 Tailscale 클라이언트를 사용하면서 기기 등록과 연결 조율을 직접 운영할 수 있다. 제어 서버 변경이 데이터 중계 서버 변경을 의미하지는 않는다. 모든 Tailscale 기능이 동일하게 지원되는 것도 아니다.

NetBird와 Netmaker는 Headscale과 달리 독립적인 네트워크 솔루션이다.

### 직접 연결과 DERP 중계

Tailscale은 NAT 통과를 시도해 직접 UDP 연결을 구성하고, 직접 연결이 어려우면 DERP 등의 중계 경로를 사용할 수 있다. 중계에서도 피어 간 암호화는 유지되지만 경로에 따라 지연이 증가할 수 있다.

```text
tailscale status   → 피어별 direct / relay 연결 상태
tailscale ping     → 대상 피어의 연결 경로와 응답
tailscale netcheck → UDP, NAT 및 DERP 접근성 진단
```

개인 모바일 접속 테스트에서는 일시적으로 UDP 탐지 실패와 DERP 중계가 관찰되었으며 Tailscale 재연결 후 접속이 회복되었다. 단일 진단 결과만으로 방화벽 차단이나 장애 원인을 확정할 수는 없다. [연결 유형 공식 문서](https://tailscale.com/kb/1257/connection-types)를 참고한다.

### Tailscale의 라우팅 역할

```text
Tailnet
├─ 기본 피어 연결 → 등록된 기기의 Tailscale IP
├─ Subnet Router → 지정된 사설망의 IP
└─ Exit Node     → 일반 인터넷 목적지
```

| 역할 | 경로 | 활용 |
| --- | --- | --- |
| 기본 피어 연결 | Tailnet 주소 | 원격 개발 호스트 접속 |
| Subnet Router | 광고·승인된 서브넷 | Tailscale 미설치 NAS, 프린터 접근 |
| Exit Node | 인터넷 기본 경로 | 외부에서 집 인터넷 회선을 경유 |

Subnet Router는 특정 네트워크로 패킷을 전달하는 게이트웨이다. Exit Node는 선택한 클라이언트의 일반 인터넷 트래픽을 중계하며 외부 서비스에는 일반적으로 출구 네트워크의 공인 IP가 보인다. 이는 IP 위조가 아니라 라우팅과 NAT의 결과다. 특정 서브넷만 터널링하는 방식과 기본 경로를 터널링하는 방식은 각각 Split Tunnel과 Full Tunnel의 사례로 볼 수 있다. Tailnet 자체 경로와 로컬 LAN 접근 예외는 별도로 적용될 수 있다.

두 역할은 한 장비에서 함께 제공할 수 있으며 기존 공유기를 대체할 필요는 없다. 설정은 [원격 개발 환경](../terminal/2026-12-12-remote-development.md)을 참고한다.

## 4. WireGuard 이외의 오버레이

| 프로젝트 | 기반 및 특징 |
|---|---|
| [ZeroTier](https://github.com/zerotier/ZeroTierOne) | 자체 프로토콜, 가상 이더넷 네트워크 |
| [Nebula](https://github.com/slackhq/nebula) | Noise 기반 암호화, 인증서와 Lighthouse를 통한 피어 탐색 |
| [EasyTier](https://github.com/EasyTier/EasyTier) | 독자적인 P2P 오버레이, 분산형 구성 |

Noise는 암호화 핸드셰이크 설계 프레임워크다. Nebula와 WireGuard가 이를 활용하더라도 서로 호환되는 프로토콜은 아니다.

## 5. 선택 기준

- 단순한 서버 VPN: WireGuard와 설정 관리 도구
- 여러 개인 기기의 원격 연결: Mesh VPN
- 제어 영역 자체 운영: Headscale 또는 자체 호스팅 가능한 독립 솔루션
- 가상 LAN 구성: L2 오버레이 지원 여부 확인
- 조직 서비스 접근: 인증·인가, 감사, 운영 정책 확인

실제 원격 개발 구성은 [원격 개발 환경](../terminal/2026-12-12-remote-development.md)을 참고한다. 프로젝트 인기도와 성장세는 [Rankings](/rankings/)에서 확인할 수 있다. 기능과 라이선스, 모바일 지원은 도입 시 각 프로젝트의 공식 문서를 확인한다.
