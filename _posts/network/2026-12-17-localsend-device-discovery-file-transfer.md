---
title: "LocalSend — 기기 발견과 로컬 파일 전송의 원리"
description: "클라우드 없는 기기 간 파일 공유를 출발점으로 UDP 멀티캐스트, HTTPS 유니캐스트, 그룹 가입과 VPN에서의 연결 범위를 이해한다."
date: 2026-12-17 17:52:00 +0900
categories: [network]
tags: [localsend, multicast, udp, https, device-discovery, peer-to-peer, tailscale]
---

Mac에서 iPhone으로 파일을 옮길 때 AirDrop은 편리하다. 하지만 Windows나 Android, Linux까지 함께 사용한다면 운영체제에 의존하지 않는 전송 방식이 필요하다. 이메일이나 클라우드에 파일을 올렸다가 내려받을 수도 있지만, 두 기기가 이미 같은 네트워크에 연결되어 있다면 외부 서버를 경유할 이유는 없다.

[LocalSend](https://localsend.org/)는 이러한 상황에서 사용하는 오픈소스 파일·텍스트 전송 도구다. macOS, iOS, Windows, Android, Linux를 지원하며, 로컬 네트워크에서 별도 계정이나 외부 서비스 없이 기기 간 전송을 수행한다.

## 1. 파일 공유 방식에서 LocalSend의 위치

파일을 다른 기기로 옮기는 방법은 **데이터를 어디에 두고 어떻게 전달하는가**로 구분할 수 있다.

```text
클라우드 공유
  기기 A ── 업로드 ──> 클라우드 저장소 ── 다운로드 ──> 기기 B

직접 전송
  기기 A ════════════ 로컬 네트워크 ════════════> 기기 B
                         LocalSend
```

| 방식 | 대표 도구 | 주된 목적 |
|---|---|---|
| 클라우드 저장·공유 | Google Drive, iCloud Drive | 기기 간 시간·장소에 독립적인 파일 접근 |
| 파일 동기화 | Syncthing | 여러 기기의 폴더 상태 유지 |
| 원격 파일 접근·전송 | SFTP, SCP | 주소와 접근 권한이 있는 서버와 파일 교환 |
| 주변 기기 간 직접 전송 | AirDrop, LocalSend | 필요할 때 대상을 선택해 파일 전달 |

기능은 일부 겹친다. LocalSend의 핵심은 지속적인 저장·동기화가 아니라, 대상을 자동으로 찾고 필요한 파일을 직접 전달하는 데 있다.

## 2. 전체 동작 구조 — 발견과 전송은 다른 문제다

파일을 보내려면 먼저 상대방에게 연결할 수 있어야 한다. 하지만 처음에는 상대방의 IP 주소나 수신 포트를 모른다. LocalSend는 이를 두 단계로 나눈다.

```text
① 기기 발견 (Discovery)

MacBook ── UDP 멀티캐스트 ──> 224.0.0.167:53317
                                 ├─ iPhone (LocalSend 실행)
                                 └─ iPad   (LocalSend 실행)

MacBook <── HTTP(S) 응답 ─────── iPhone / iPad
        상대방 IP·기기 이름·서비스 포트 파악

② 파일 전송 (Transfer)

MacBook ── HTTPS 요청 ─────────> iPhone:53317
        <── 전송 수락 및 세션 정보 ──
        ══ TCP 기반 HTTPS 파일 전송 ══>
```

위 그림은 암호화를 활성화한 일반적인 업로드 흐름이다. 발견 단계의 상대 기기는 일반적으로 HTTP(S) 등록 요청으로 응답하고, 필요하면 UDP 멀티캐스트로도 응답할 수 있다.

기기 정보를 알게 되면 모든 기기에 파일을 보낼 필요가 없다. 선택한 기기의 개별 IP 주소에 연결한다.

## 3. 기기 발견 — 왜 UDP 멀티캐스트인가?

같은 LAN에서도 모든 기기의 IP를 미리 아는 것은 아니다. 발견 단계에서는 메시지를 어디로 보내느냐가 중요하다.

| 전달 방식 | 대상 | 발견 관점 |
|---|---|---|
| Unicast | 특정 IP | 상대방 주소를 알고 있어야 한다. |
| Broadcast | 해당 브로드캐스트 범위 전체 | 모두에게 메시지를 보내며 관심 없는 호스트도 처리 대상이 될 수 있다. |
| Multicast | 특정 그룹 | 해당 그룹에 관심 있는 수신자가 메시지를 받을 수 있다. |

LocalSend는 기본적으로 `224.0.0.167`이라는 IPv4 멀티캐스트 그룹 주소와 UDP `53317` 포트를 사용한다. 주소와 포트는 변경할 수 있다.

```text
LocalSend 실행
  ↓
Socket API로 멀티캐스트 그룹 가입
  ↓
OS가 인터페이스별 그룹 수신 상태 관리
  ↓
기기 정보 안내 메시지 전송·수신
  ↓
상대의 개별 IP 주소와 수신 포트 파악
```

멀티캐스트 그룹은 특정 IP 주소에 대응하는 논리적 수신자 집합이다. 개별 기기의 IP를 변경하거나 별도의 VLAN에 가입하는 것이 아니다. IPv4에서는 IGMP로 인접 라우터에 수신 의사를 알릴 수 있고, 스위치의 IGMP Snooping은 이를 관찰해 일반적인 멀티캐스트 전달을 최적화한다.

다만 LocalSend의 기본 주소는 링크 로컬 멀티캐스트 범위(`224.0.0.0/24`)에 속한다. [RFC 4541](https://datatracker.ietf.org/doc/html/rfc4541)은 이 범위의 비-IGMP 패킷을 모든 전달 가능 포트로 보내도록 권고한다. 실제 링크에서 여러 장비로 프레임이 전달되더라도 OS와 소켓의 그룹 수신 처리에 의해 필요한 응용이 메시지를 받는다. 멀티캐스트를 사용한다고 항상 스위치의 포트별 전달 제한까지 보장되는 것은 아니다.

UDP를 사용하는 이유는 발견 메시지를 보낼 때 개별 상대와 TCP 연결부터 수립할 필요가 없기 때문이다. 장치 발견에 실패할 경우 LocalSend는 HTTP 기반 탐색이나 직접 IP 지정도 지원한다.

## 4. 실제 파일 전송 — 왜 TCP 기반 HTTPS인가?

발견 단계에서는 상대의 존재를 알아내면 되지만, 파일은 손실 없이 전달해야 한다. 발견에 사용한 UDP 멀티캐스트를 실제 파일 전송에도 그대로 사용할 필요는 없다.

```text
LocalSend 송신자 (HTTP Client)       수신자 (HTTP Server)
             │                                 │
             ├──── 파일 메타데이터 전송 ────────>│
             │<─── 수락 및 세션·파일 토큰 ───────┤
             ├════ 파일 본문 업로드 ═══════════>│
             │<─── 전송 결과 ───────────────────┤
```

수신자가 HTTP 서버 역할을 수행하며, 송신자는 파일 정보부터 전달하고 수락된 파일을 업로드한다. TCP가 전송 순서와 손실 복구를 담당하고, HTTPS 모드에서는 TLS가 통신 내용을 암호화하고 무결성을 보호한다. 공식 프로토콜에는 암호화를 끌 때 사용하는 HTTP 모드도 정의되어 있으므로, 암호화를 활성화한 상태로 사용하는 것이 좋다.

| 계층 | 기기 발견 | 파일 전송 |
|---|---|---|
| 응용 | LocalSend 안내 메시지 | LocalSend REST API |
| 보안 | UDP 안내 메시지 자체는 TLS로 보호되지 않음 | TLS (HTTPS 모드) |
| 전송 (L4) | UDP | TCP |
| 네트워크 (L3) | IP Multicast | IP Unicast |
| 링크 (L2) | 멀티캐스트 MAC 기반 전달 | 다음 홉 MAC 기반 전달 |

같은 `53317`을 사용하더라도 UDP 포트와 TCP 포트는 별개의 통신 종단이다.

## 5. 같은 네트워크란 무엇인가? — Tailscale과의 관계

LocalSend의 일반적인 사용 환경은 같은 Wi-Fi 또는 동일한 로컬 네트워크에 있는 기기다. 인터넷에 연결할 필요는 없지만, 기기끼리 통신할 수 있는 경로는 필요하다. 게스트 Wi-Fi의 AP Isolation 등으로 기기 간 통신이 막혀 있으면 같은 Wi-Fi 이름에 연결되어 있어도 전송이 실패할 수 있다.

```text
[같은 LAN]
MacBook ── UDP Multicast 발견 ──> iPhone
        ══ HTTPS 파일 전송 ════>

[서로 다른 LAN / 같은 Tailnet]
MacBook ═════ Tailscale IP 터널 ═════ iPhone
        ── 대상 IP를 지정한 HTTPS ──>
        - - 로컬 멀티캐스트 발견 - X
```

Tailscale은 각 기기에 가상 IP를 부여해 서로 다른 네트워크에서도 IP 통신 경로를 제공하는 L3 VPN이다. 그러나 **같은 Tailnet에 속하는 것과 같은 LAN에 속하는 것은 다르다.**

### 왜 Tailscale에서는 자동 발견이 되지 않는가?

일반적인 Tailscale 피어 연결은 유니캐스트를 중심으로 동작한다. LAN의 브로드캐스트나 일반 IP 멀티캐스트를 다른 피어에게 자동으로 복제·전달하지 않는다.

| IP 전달 방식 | Tailscale 기본 피어 연결 |
|---|---|
| Unicast | 대상 피어 IP로 전달 가능 |
| Broadcast | LAN 브로드캐스트 전파 미지원 |
| Multicast | 일반적인 그룹 패킷 전달 미지원 |

```text
집의 MacBook                              외부의 iPhone
LocalSend 실행                            LocalSend 실행
  └─ 그룹 가입                              └─ 그룹 가입
       │                                         │
       ├── UDP → 224.0.0.167 ── X ────────────────┤
       │             Tailnet으로 그룹 패킷 전파 안 됨
       │
       └── TCP → iPhone의 Tailscale IP ─────────>│
                     개별 피어 연결 가능
```

두 기기가 같은 멀티캐스트 주소의 그룹에 가입하더라도, 그룹 정보가 Tailscale의 피어 전달 경로로 자동 변환되지는 않는다. 그룹 가입은 수신 의사 표시이며 네트워크 장비가 패킷을 상대방에게 전달한다는 보장은 아니다.

**이것은 L3 VPN 자체의 본질적인 한계가 아니라 Tailscale의 구현 특성이다.** IP Multicast는 L3 기능이므로 멀티캐스트 라우팅을 지원하는 VPN도 구현할 수 있다. 다만 LocalSend의 기본 주소인 `224.0.0.167`은 링크 로컬 범위(`224.0.0.0/24`)여서 일반적인 IP 멀티캐스트 라우팅으로도 다른 링크까지 전달하지 않는다. 따라서 VPN의 그룹 전달 지원 여부와 그룹 주소 자체의 범위를 따로 판단해야 한다. [RFC 5771 §4](https://datatracker.ietf.org/doc/html/rfc5771#section-4), [Tailscale의 일반 멀티캐스트 지원 요청](https://github.com/tailscale/tailscale/issues/11134)을 참고한다.

### 자동 발견 없이 직접 연결할 수 있는가?

그래서 자동 발견이 되지 않아도 상대의 Tailscale IP를 직접 입력해 연결을 시도할 수 있다. 실제 전송에는 수신 기기에서 LocalSend 서버가 실행 중이고 VPN 인터페이스를 통해 해당 포트에 접근할 수 있어야 한다. 방화벽, Tailnet 접근 정책, 모바일 OS의 앱 실행 상태에 따라서도 결과가 달라진다. 이 구성은 원리상 가능한 접근이며 모든 플랫폼에서의 동작을 검증한 것은 아니다.

| 도구 | 해결하는 문제 |
|---|---|
| Tailscale | 서로 다른 네트워크의 기기 사이에 IP 통신 경로 확보 |
| LocalSend | 기기 발견과 파일 전송 |

같은 LAN에서는 Tailscale 없이 LocalSend만으로 충분하다. 원격 연결의 상세 구조는 [VPN 기술과 도구 생태계](2026-12-12-vpn-ecosystem.md)를 참고한다.

## 6. 터미널에서 사용하는 LocalSend CLI

LocalSend는 GUI 앱 외에도 동일한 LocalSend Protocol v2를 사용하는 공식 CLI(`localsend-cli`)를 제공한다. 터미널에서 파일·디렉터리·텍스트를 전송할 수 있어 개발 결과물이나 로그를 모바일 기기로 전달할 때 유용하다. 수신 기기에는 LocalSend 앱 등을 실행해 둔다.

macOS 또는 Linux에서 Homebrew로 설치할 수 있다.

```bash
brew install localsend-cli
```

```bash
# 기기 자동 발견 후 대상을 선택
localsend-cli send report.pdf

# 대상 IP 직접 지정 (예: Tailscale IP)
localsend-cli send --to 100.64.0.10 report.pdf

# 명령의 출력이나 텍스트 전송
echo "Hello" | localsend-cli send --to "iPhone" --text -
```

IP를 직접 지정하면 기본 포트 `53317`에 HTTPS로 접속을 시도한다. 따라서 멀티캐스트 발견과 실제 연결을 분리해서 확인하는 데에도 유용하다. 위 IP와 기기 이름은 예시이며 실제 수신 기기의 주소·이름으로 바꿔야 한다.

GUI와 CLI가 서로 다른 파일 전송 방식을 사용하는 것은 아니다. 동일한 프로토콜을 사용하되 사용자가 대상을 선택하고 전송을 요청하는 인터페이스가 다르다. CLI는 공식 문서에서 송신용 터미널 클라이언트로 안내하며, GUI의 수신 기능까지 동일하게 제공한다고 가정하지 않는다. 자세한 옵션은 [공식 CLI 문서](https://github.com/localsend/localsend#command-line-interface) 및 `localsend-cli --help`를 참고한다.

## 7. 정리

LocalSend는 단순히 파일을 보내는 애플리케이션이면서, 하나의 서비스를 구성할 때 서로 다른 네트워크 기술이 어떤 역할을 맡는지 보여주는 좋은 사례다.

- UDP Multicast: 주소를 모르는 주변 기기에 존재를 알린다.
- TCP Unicast: 선택한 기기와 신뢰성 있는 연결을 맺어 파일을 전달한다.
- TLS: HTTPS 전송 구간의 데이터를 보호한다.
- VPN: 필요할 때 서로 다른 네트워크 사이의 IP 연결 경로를 제공한다.

**기기 발견과 연결 가능성, 실제 데이터 전달은 구분해야 한다.** 이 관계를 이해하면 로컬 네트워크에서 기기가 검색되지 않는 경우에도 문제를 어느 단계에서 확인할지 판단할 수 있다.

## References

- [LocalSend 공식 사이트](https://localsend.org/)
- [LocalSend Protocol v2.2](https://github.com/localsend/protocol)
- [LocalSend 공식 저장소 — Troubleshooting](https://github.com/localsend/localsend#troubleshooting)
- [RFC 4541 — IGMP/MLD Snooping Switches](https://datatracker.ietf.org/doc/html/rfc4541)
- [Tailscale — General-purpose multicast support 요청](https://github.com/tailscale/tailscale/issues/11134)
