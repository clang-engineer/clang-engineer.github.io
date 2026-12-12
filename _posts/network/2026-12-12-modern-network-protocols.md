---
title: "현대 네트워크 프로토콜의 발전과 구조"
description: "QUIC, HTTP/3, WireGuard, Noise, MASQUE, 암호화 DNS, Mosh의 역할과 관계"
date: 2026-12-12 12:00:00 +0900
categories: [network]
tags: [network, quic, wireguard, tls, dns, mosh]
---

기존 TCP/IP 기반 네트워크는 범용성과 안정성을 중심으로 발전해 왔다. 모바일 환경과 클라우드의 확산으로 연결 지연, 네트워크 전환, 암호화, 터널링을 개선하는 기술이 등장했다. 이 글은 개별 설정법보다 기술의 역할과 관계를 중심으로 정리한다.

## 1. 전체 기술 지도

```text
Network Protocols (주요 역할별 분류)
├── Application
│   ├── HTTP/1.1 → HTTP/2 → HTTP/3
│   ├── WebSocket / WebTransport
│   ├── SSH / Mosh
│   └── DNS / DoT / DoH / DoQ
├── Transport
│   ├── TCP / UDP
│   └── QUIC
├── Security
│   ├── SSL → TLS → TLS 1.3
│   └── Noise Protocol Framework
└── VPN & Tunneling
    ├── IPsec / IKEv2
    ├── OpenVPN
    ├── WireGuard
    └── MASQUE
```

엄밀한 OSI 계층 구분이 아니라 주요 역할에 따른 분류다. Noise는 프로토콜 설계 프레임워크이고 MASQUE는 HTTP 기반 터널링 기술군이다.

## 2. 주요 기술 비교

| 기술 | 등장·표준화 시기 | 핵심 역할 |
|---|---|---|
| Mosh | 2012 | 이동 환경의 원격 셸 |
| Noise | 2010년대 | 암호화 핸드셰이크 설계 |
| WireGuard | 2015~2020 | 경량 암호화 VPN |
| DoT | 2016 | TLS 기반 DNS |
| TLS 1.3 | 2018 | 안전한 암호화 통신 |
| DoH | 2018 | HTTPS 기반 DNS |
| QUIC | 2021 | 암호화된 다중 스트림 전송 |
| HTTP/3 | 2022 | QUIC 기반 HTTP |
| DoQ | 2022 | QUIC 기반 DNS |
| MASQUE | 2022~ | HTTP 기반 터널링 |
| WebTransport | 2020년대 | 실시간 양방향 웹 통신 |

## 3. 전송 계층의 변화: QUIC

```text
기존 HTTPS          HTTP/3
HTTP/2              HTTP/3
   ↓                   ↓
TLS                 QUIC (TLS 1.3 통합)
   ↓                   ↓
TCP                 UDP
   ↓                   ↓
IP                  IP
```

화살표는 하위 전송 기술에 대한 의존 관계다. QUIC은 UDP 위에서 신뢰성 있는 전송, 혼잡 제어, 암호화, 스트림 다중화를 구현한다.

- 연결 수립 지연 감소
- 스트림 간 Head-of-Line Blocking 완화
- IP 주소 변경 시 연결 유지 지원
- TLS 1.3 기반 암호화

HTTP/3는 QUIC을 전송 계층으로 사용하는 HTTP 표준이다.

## 4. VPN의 변화: WireGuard

WireGuard는 IP 패킷을 암호화하여 UDP 패킷으로 캡슐화하는 VPN 프로토콜이다.

```text
원본 IP 패킷
  ↓ 암호화
WireGuard 메시지
  ↓ UDP/IP 캡슐화
외부 네트워크
  ↓ 수신 및 복호화
원본 IP 패킷
```

기존 IPsec이나 OpenVPN에 비해 프로토콜과 설정 구조의 단순화를 지향한다. 피어 탐색, 중앙 계정 관리, 자동 키 배포는 상위 솔루션이 담당한다.

```text
Mesh VPN 솔루션
├── Tailscale
├── NetBird
└── Netmaker
    공통 기반 기술: WireGuard
                       ↓
                      UDP/IP
```

Headscale은 Tailscale 클라이언트가 사용할 수 있는 자체 호스팅 제어 서버 구현체다. WireGuard 자체는 TLS를 사용하는 VPN이 아니다.

## 5. 암호화 프로토콜과 프레임워크

### TLS 1.3

TLS 1.2의 일부 오래된 암호화 방식을 제거하고 핸드셰이크 구조를 단순화했다. HTTPS뿐 아니라 다양한 애플리케이션 프로토콜에서 활용한다.

### Noise Protocol Framework

목적에 맞는 안전한 암호화 핸드셰이크 패턴을 설계하기 위한 프레임워크다. TLS의 하위 기술이나 후속 버전이 아니며, WireGuard는 Noise 기반 핸드셰이크를 사용한다.

## 6. 터널링의 변화: MASQUE

MASQUE는 HTTP를 통해 다른 네트워크 트래픽을 프록시하거나 터널링하는 기술군이다.

```text
UDP 데이터그램 / IP 패킷
        ↓
CONNECT-UDP / CONNECT-IP
        ↓
HTTP 프록시
        ↓
목적지 네트워크
```

HTTP/3 및 QUIC과 결합해 프록시, VPN, 네트워크 중계에 활용할 수 있다. WireGuard와 달리 HTTP 기반 프록시 인프라를 활용한다.

## 7. DNS 암호화

```text
DNS
├── 일반 DNS : UDP/TCP
├── DoT      : TLS
├── DoH      : HTTPS
└── DoQ      : QUIC
```

DoT(DNS over TLS), DoH(DNS over HTTPS), DoQ(DNS over QUIC)는 클라이언트와 DNS 리졸버 사이의 질의를 암호화한다. 전체 인터넷 트래픽의 익명성을 보장하지는 않는다.

## 8. 원격 셸의 변화: Mosh

SSH는 일반적으로 TCP 기반 원격 셸을 제공한다. Mosh는 SSH로 초기 인증과 서버 실행을 수행한 뒤 UDP 기반의 자체 상태 동기화 프로토콜을 사용한다.

```text
Mosh
├── 초기 인증 및 서버 실행 : SSH
└── 터미널 상태 동기화    : UDP
```

네트워크 지연, 일시적인 연결 단절, IP 주소 변경이 발생하는 모바일 환경에 유용하다. SSH의 파일 전송이나 포트 포워딩까지 대체하지는 않는다.

SSH가 터미널 출력 스트림을 전달하는 것과 달리 Mosh는 화면 상태를 동기화한다. 최신 화면에 빠르게 수렴하는 대신 중간 출력과 전체 스크롤백을 보장하지 않는다. 이동성은 네트워크 연결의 특성이고 작업 프로세스의 지속성은 tmux 같은 별도 계층의 역할이다. [원격 개발 환경](../terminal/2026-12-12-remote-development.md)에서 실제 적용과 호환성 사례를 다룬다.

## 9. 발전 방향

| 관점 | 기존 구조 | 발전 방향 |
|---|---|---|
| 전송 | TCP 중심 | QUIC 기반 전송 |
| 보안 | 선택적 암호화 | 암호화 기본 적용 확대 |
| 연결 | 주소 중심 | 이동성 및 연결 유지 |
| VPN | 복잡한 터널 설정 | 경량 터널 및 자동 관리 |
| DNS | 평문 질의 | 암호화된 질의 |
| 원격 접속 | 연결 중심 | 상태 동기화 중심 |

기존 프로토콜이 모두 대체되는 것은 아니다. 사용 목적에 따라 공존한다.

## 10. 학습 로드맵

```text
TCP/IP 기초
├── TCP / UDP
│   └── QUIC → HTTP/3, DoQ, WebTransport
├── 암호화 통신
│   ├── TLS 1.3 → DoT, DoH(HTTPS 경유)
│   └── Noise → WireGuard → Mesh VPN 솔루션
├── HTTP → MASQUE
└── SSH → Mosh의 초기 인증
```

화살표는 대표적인 기술 활용 관계를 나타내며 모든 구현의 필수 의존성을 뜻하지 않는다.

실제 서버의 인터페이스, 라우팅, 소켓, DNS 진단은 [리눅스 네트워크 기초](../linux/2026-07-11-network-basics-ip-ss.md)를 참고한다.

## References

- [TLS 1.3 — RFC 8446](https://www.rfc-editor.org/rfc/rfc8446)
- [QUIC — RFC 9000](https://www.rfc-editor.org/rfc/rfc9000)
- [HTTP/3 — RFC 9114](https://www.rfc-editor.org/rfc/rfc9114)
- [WireGuard](https://www.wireguard.com/)
- [Noise Protocol Framework](https://noiseprotocol.org/)
- [MASQUE Working Group](https://datatracker.ietf.org/wg/masque/about/)
- [CONNECT-UDP — RFC 9298](https://www.rfc-editor.org/rfc/rfc9298)
- [CONNECT-IP — RFC 9484](https://www.rfc-editor.org/rfc/rfc9484)
- [DoT — RFC 7858](https://www.rfc-editor.org/rfc/rfc7858)
- [DoH — RFC 8484](https://www.rfc-editor.org/rfc/rfc8484)
- [DoQ — RFC 9250](https://www.rfc-editor.org/rfc/rfc9250)
- [WebTransport](https://www.w3.org/TR/webtransport/)
- [Mosh](https://mosh.org/)
