---
title: "현대 네트워크 프로토콜의 발전과 구조"
description: "QUIC, HTTP/3, WireGuard, Noise, MASQUE, 암호화 DNS, Mosh의 역할과 관계"
date: 2026-12-12 12:00:00 +0900
categories: [network]
tags: [network, quic, wireguard, tls, dns, mosh]
---

현대 네트워크의 변화는 TCP를 UDP로 교체하는 단순한 흐름이 아니다. 전송 신뢰성, 암호화, 연결 식별, 터널링, 애플리케이션 상태를 각각 목적에 맞게 재설계하는 과정이다.

## 1. 전체 구조

```text
Application   HTTP/2    HTTP/3     DNS       SSH       Mosh
                 |         |        |         |         |
Security        TLS        |       TLS*       |        SSP
                 |         |        |         |         |
Transport       TCP       QUIC     TCP       TCP       UDP
                 |         |        |         |         |
                 |        UDP       |         |         |
                 +---------+--------+---------+---------+
                                     IP
```

* DNS는 일반 UDP/TCP, DoT, DoH, DoQ 등 여러 전송 방식을 지원한다. QUIC은 TLS 1.3 핸드셰이크를 통합하고, SSH와 SSP는 자체 보안 구조를 가진다.

VPN은 이 스택 전체를 다시 감쌀 수 있다. 따라서 WireGuard와 QUIC은 모두 UDP를 사용하지만 서로 대체하는 기술이 아니다.

## 2. 기존 구조의 한계와 변화의 배경

TCP는 신뢰성 있는 순서 보장 바이트 스트림을 제공한다. UDP는 데이터그램 경계를 유지하지만 재전송이나 순서 보장을 제공하지 않는다.

| 관점 | TCP | UDP |
|---|---|---|
| 통신 단위 | 바이트 스트림 | 데이터그램 |
| 연결 수립 | 3-way handshake | 자체 절차 없음 |
| 신뢰성 | 재전송 및 순서 보장 | 상위 프로토콜 책임 |
| 혼잡 제어 | 제공 | 상위 프로토콜 책임 |

TCP 연결은 일반적으로 출발지·목적지 IP와 포트로 식별된다. Wi-Fi에서 모바일 네트워크로 이동하면 주소가 바뀌어 기존 연결이 끊길 수 있다. NAT는 주소와 포트를 변환하며, 매핑이 만료되면 외부에서 들어오는 패킷이 전달되지 않을 수 있다.

또한 방화벽과 NAT 등 중간 장비가 기존 TCP 동작을 전제로 구현되면 새로운 전송 기능을 배포하기 어렵다. 이를 프로토콜 경직화(ossification)라고 한다. UDP 위의 사용자 공간 구현은 운영체제 커널 변경 없이 전송 기능을 배포하기 쉽지만, UDP 차단이나 경로 MTU, 혼잡 제어 문제까지 없어지는 것은 아니다.

## 3. 전송 계층의 재설계: QUIC

QUIC은 UDP 위에서 신뢰성, 혼잡 제어, 다중 스트림, 암호화를 구현하는 전송 프로토콜이다.

```text
QUIC Connection
├── Connection ID : 주소와 독립적인 연결 식별
├── TLS handshake : 인증 및 키 합의
├── Stream A      : 독립적인 순서 보장
├── Stream B      : 독립적인 순서 보장
└── Recovery      : ACK, 손실 감지, 혼잡 제어
        |
       UDP
```

### Head-of-Line Blocking

HTTP/2는 여러 요청을 하나의 TCP 연결에 다중화하지만 TCP는 전체 바이트 스트림의 순서를 보장한다.

```text
HTTP/2 over TCP
TCP byte order: [A1][B1][A2 X][B2][C1]
                       손실 이후 전달 대기

HTTP/3 over QUIC
Stream A: [A1][A2 X][A3 대기]
Stream B: [B1][B2 정상 전달]
Stream C: [C1 정상 전달]
```

QUIC은 스트림별로 순서를 보장하므로 다른 스트림이 손실 복구를 기다릴 필요가 없다. 다만 하나의 패킷에 여러 스트림의 데이터가 들어갈 수 있고, 연결 단위 혼잡 제어의 영향은 공유한다.

### 연결 수립과 이동성

일반적인 신규 TCP + TLS 1.3 연결은 TCP 수립과 TLS 수립을 순차적으로 수행한다. QUIC은 전송과 암호화 핸드셰이크를 결합해 일반적으로 1 RTT 후 애플리케이션 데이터를 전송할 수 있다. 재접속 시 조건에 따라 0-RTT도 가능하지만 재전송 공격 위험 때문에 모든 요청에 적합하지 않다.

Connection ID와 경로 검증(PATH_CHALLENGE/PATH_RESPONSE)을 통해 주소가 바뀌어도 연결을 유지할 수 있다. 상대방 정책, 경로 상태에 따라 이동이 실패할 수도 있다.

## 4. 웹 통신의 발전

| 기술 | 기반 | 핵심 변화 |
|---|---|---|
| HTTP/1.1 | TCP | 지속 연결, 텍스트 기반 메시지 |
| HTTP/2 | TCP | 바이너리 프레이밍, 다중 스트림, HPACK |
| HTTP/3 | QUIC | 전송 계층의 스트림 독립성, QPACK |

HTTP/2의 다중화는 애플리케이션 계층의 개선이고 HTTP/3의 변화는 전송 계층까지 확장된다. HTTP의 메서드와 상태 코드 같은 의미 체계는 유지된다.

### WebSocket과 WebTransport

WebSocket은 양방향 메시지 채널을 제공한다. 일반적인 HTTP/1.1 구현은 Upgrade로 연결을 전환하며, HTTP/2와 HTTP/3에서도 확장 CONNECT 방식이 존재한다.

WebTransport는 HTTP/3 기반 세션에서 단방향·양방향 스트림과 비신뢰성 데이터그램을 제공한다.

```text
WebSocket               WebTransport
[ordered messages]      ├── reliable stream A
        |               ├── reliable stream B
    connection          └── unreliable datagrams
```

채팅처럼 순서 보장이 필요한 통신에는 WebSocket이 충분할 수 있다. 게임 위치 정보처럼 오래된 데이터의 재전송 가치가 낮은 경우 데이터그램이 유용하다. WebTransport가 모든 WebSocket 사용 사례를 대체하는 것은 아니다.

## 5. 암호화 통신: TLS와 Noise

### TLS 1.3

```text
Client                          Server
  |--- ClientHello + key share -->|
  |<-- ServerHello + key share ---|
  |<-- encrypted authentication --|
  |--- Finished ----------------->|
  |<== encrypted application ====>|
```

키 교환으로 공유 비밀을 만들고, 일반적인 HTTPS에서는 인증서와 서명으로 서버 신원을 검증한다. 이후 대칭키 기반 AEAD로 기밀성과 무결성을 제공한다. TLS 1.3은 오래된 암호 방식과 정적 RSA 키 교환을 제거하고 핸드셰이크를 단순화했다.

QUIC은 TLS 레코드를 UDP로 전달하는 방식이 아니라 TLS 핸드셰이크와 키 도출을 사용하고 자체 패킷 보호를 수행한다.

### Noise Protocol Framework

Noise는 완성된 범용 전송 프로토콜이 아니라 Diffie-Hellman 키 교환과 인증을 조합하는 핸드셰이크 패턴의 프레임워크다. 예를 들어 XX 패턴은 상대의 정적 공개키를 사전에 모르는 경우, IK 패턴은 개시자가 상대 정적 공개키를 아는 경우에 활용된다. WireGuard는 IK 계열의 변형을 사용한다.

| 관점 | TLS 1.3 | Noise |
|---|---|---|
| 성격 | 표준 보안 프로토콜 | 핸드셰이크 설계 프레임워크 |
| 인증 | 인증서, PSK 등 | 선택한 패턴과 신뢰 모델 |
| 활용 | HTTPS, QUIC 등 | WireGuard 등 개별 프로토콜 |

## 6. VPN과 터널링: IPsec, OpenVPN, WireGuard, MASQUE

VPN은 원본 네트워크 패킷을 다른 네트워크를 통해 전달할 수 있도록 캡슐화한다.

```text
Application -> TCP/UDP -> inner IP
                             |
                        VPN interface
                             |
                    encrypted tunnel payload
                             |
                        outer UDP/IP
                             |
                       physical network
```

IPsec은 IP 계층의 보안을 제공하며 IKEv2로 보안 연관과 키를 협상하는 구성이 일반적이다. OpenVPN은 TLS 기반 제어 채널과 별도 데이터 채널을 사용하며 UDP 또는 TCP 전송을 지원한다. WireGuard는 고정된 현대 암호 기술과 공개키 기반 피어 구성을 통해 설계를 단순화한다.

### WireGuard의 내부 구조

```text
Application
    |
OS routing table
    |
wg0 (virtual interface)
    |
AllowedIPs -> peer public key
    |
encrypt inner IP packet
    |
UDP socket -> physical network -> peer
```

AllowedIPs는 송신 시 목적지에 해당하는 피어를 선택하고, 수신 시 해당 피어가 보낼 수 있는 원본 주소를 검증한다. 인증된 패킷의 외부 주소를 학습해 피어의 주소 변경에도 대응한다. NAT 뒤의 피어는 필요할 때 keepalive로 매핑을 유지할 수 있다.

WireGuard 자체는 사용자 계정 관리, 피어 발견, NAT traversal 전체를 해결하지 않는다. Tailscale, NetBird 등의 상위 솔루션이 제어 평면과 연결 조정을 제공한다. 자세한 도구 비교는 [VPN 생태계](2026-12-12-vpn-ecosystem.md)를 참고한다.

### MASQUE: HTTP 기반 터널링

```text
Client == HTTP connection ==> Proxy --> Destination
          CONNECT-UDP          |         UDP service
          CONNECT-IP           +-------> IP network
```

기존 HTTP CONNECT는 일반적으로 TCP 터널을 구성한다. CONNECT-UDP는 UDP 데이터그램, CONNECT-IP는 IP 패킷을 HTTP 프록시를 통해 전달한다. HTTP/3에서는 QUIC 데이터그램을 활용할 수 있다.

| 관점 | WireGuard | MASQUE |
|---|---|---|
| 설계 중심 | 암호화 IP 터널 | HTTP 기반 프록시 및 터널 |
| 인증 | 피어 공개키 | HTTP 및 보안 계층의 인증 |
| 인프라 | VPN 피어 | HTTP 프록시 |
| 전달 단위 | IP 패킷 | UDP 또는 IP 등 |

프록시가 터널의 종단이라는 점과 애플리케이션 자체의 종단 간 암호화는 구분해야 한다.

## 7. DNS와 개인정보 보호

```text
Application -> Stub resolver -> Recursive resolver -> Authoritative DNS
                  |                 |
                  +-- DoT/DoH/DoQ --+
```

| 방식 | 전송 | 일반적인 포트 |
|---|---|---|
| DNS | UDP/TCP | 53 |
| DoT | TLS/TCP | 853 |
| DoH | HTTPS | 443 |
| DoQ | QUIC/UDP | 853 |

DoT는 전용 포트로 운영 정책을 적용하기 쉽고, DoH는 HTTPS 인프라를 활용하며, DoQ는 QUIC 스트림을 활용한다. 이들은 주로 클라이언트와 리졸버 사이의 질의를 보호하며 리졸버 자체에는 질의가 노출된다.

DNSSEC은 DNS 데이터의 출처 인증과 무결성을 검증하지만 질의를 암호화하지 않는다. ECH는 TLS ClientHello 내부의 민감한 정보를 보호하는 기술로 DNS 암호화와는 별개다. 목적지 IP나 트래픽 패턴까지 모두 숨기는 것은 아니다.

## 8. 연결 이동성과 상태 동기화: Mosh

SSH는 일반적으로 TCP를 통해 터미널 입출력 바이트를 전달한다. Mosh는 SSH로 인증 및 서버 실행을 수행한 뒤 UDP 기반 SSP(State Synchronization Protocol)로 터미널 상태를 동기화한다.

```text
SSH : input/output byte stream
Mosh: client screen state <== SSP ==> server terminal state
                                      |
                                     PTY
                                      |
                                    shell
```

Mosh는 로컬 입력을 예측해 화면에 표시하고 서버 상태에 맞춰 보정한다. 일시적인 단절 후 최신 화면으로 수렴할 수 있지만 모든 중간 출력과 전체 스크롤백을 보장하지 않는다. 파일 전송과 포트 포워딩은 SSH의 영역이다.

| 기술 | 유지하려는 대상 |
|---|---|
| QUIC | 전송 연결과 스트림 |
| WireGuard | 암호화 피어 통신 |
| Mosh | 원격 터미널 화면 상태 |
| tmux | 서버 측 작업 세션과 프로세스 |

실제 적용과 호환성 사례는 [원격 개발 환경](../terminal/2026-12-12-remote-development.md)을 참고한다.

## 9. 실제 패킷 흐름: VPN 위의 HTTP/3

```text
Browser
  HTTP/3 -> QUIC -> UDP -> inner IP
                              |
                          WireGuard
                              |
                      outer UDP -> outer IP
                              |
                         Internet
                              |
                      VPN peer decrypt
                              |
                       destination server
```

VPN의 라우팅 정책에 따라 목적지 트래픽이 터널로 들어간다. VPN 피어에서 외부 캡슐화가 제거되더라도 QUIC의 애플리케이션 암호화는 유지된다. 터널 헤더로 인해 유효 MTU가 줄어들 수 있으므로 큰 패킷의 전달 문제를 진단할 때 경로 MTU도 고려해야 한다.

## 10. 발전 연대표와 학습 방향

| 시기 | 대표 기술 |
|---|---|
| 1980년대 | TCP, UDP, DNS |
| 1990년대 | HTTP, SSL/TLS, IPsec |
| 2012 | Mosh |
| 2015 | HTTP/2 |
| 2016 | DoT |
| 2018 | TLS 1.3, DoH |
| 2020 | WireGuard Linux 커널 통합 |
| 2021 | IETF QUIC |
| 2022 | HTTP/3, DoQ, CONNECT-UDP |
| 2023 | CONNECT-IP |

연도는 대표 공개 또는 표준화 이정표이며 모든 기술의 최초 개발 시점을 의미하지 않는다.

현대 프로토콜을 이해하려면 먼저 IP 라우팅과 TCP/UDP를 학습하고, 그 위에서 전송·보안·터널링·애플리케이션 상태가 어떻게 분리되는지 살펴보는 것이 좋다. 실제 서버 진단은 [리눅스 네트워크 기초](../linux/2026-07-11-network-basics-ip-ss.md)를 참고한다.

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

- [TCP — RFC 9293](https://www.rfc-editor.org/rfc/rfc9293)
- [HTTP/2 — RFC 9113](https://www.rfc-editor.org/rfc/rfc9113)
- [QUIC TLS — RFC 9001](https://www.rfc-editor.org/rfc/rfc9001)
- [QUIC Loss Detection — RFC 9002](https://www.rfc-editor.org/rfc/rfc9002)
- [QUIC Datagrams — RFC 9221](https://www.rfc-editor.org/rfc/rfc9221)
- [WebSocket — RFC 6455](https://www.rfc-editor.org/rfc/rfc6455)
- [IPsec — RFC 4301](https://www.rfc-editor.org/rfc/rfc4301)
- [DNSSEC — RFC 4033](https://www.rfc-editor.org/rfc/rfc4033)
