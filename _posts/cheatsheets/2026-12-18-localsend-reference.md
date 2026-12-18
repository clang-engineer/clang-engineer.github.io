---
title: "LocalSend — 기기 발견·전송 원리와 CLI 치트시트"
description: "GUI·CLI 파일 송수신, 별칭·IP로 대상 지정, 텍스트 전송, 기기 페어링과 브라우저 링크 수신을 정리한다."
date: "2026-12-18 00:00:00 +0900"
updated: "2026-12-18 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["localsend"]
permalink: "/reference/tools/localsend/"
render_with_liquid: false
---

> LocalSend는 같은 네트워크에서 기기 간 파일·텍스트를 직접 전달하는 도구다. 공식 앱과 `localsend-cli`는 서로 파일·텍스트를 주고받을 수 있다.

## 파일 공유 방식에서 LocalSend의 위치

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

## 전체 동작 구조 — 발견과 전송은 다른 문제다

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

## 기기 발견 — 왜 UDP 멀티캐스트인가?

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

## 실제 파일 전송 — 왜 TCP 기반 HTTPS인가?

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

## 같은 네트워크란 무엇인가? — Tailscale과의 관계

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

같은 LAN에서는 Tailscale 없이 LocalSend만으로 충분하다. 원격 연결의 상세 구조는 [VPN 기술과 도구 생태계](https://clang-engineer.github.io/posts/network/2026-12-12-vpn-ecosystem/)를 참고한다.

## CLI — 설치와 사용

### 1. 설치와 사용 환경

```sh
brew install --cask localsend   # GUI (macOS)
brew install localsend-cli       # CLI (macOS/Linux)
localsend-cli --help
```

GUI는 iOS·Android·Windows·macOS·Linux에서 사용할 수 있다. 모바일 기기에는 공식 앱을 설치한다. GUI 수신 탭에서 요청을 수락하는 것이 기본 흐름이다. 아래 CLI 사용법은 `localsend-cli` 1.19.1 기준이다.

### 2. send 명령 읽기

```text
localsend-cli send [--to TARGET] PATH...
                      │           └─ 보낼 파일·디렉터리
                      └─ 수신 기기 이름 또는 IP

localsend-cli send --to TARGET --text TEXT
                                        └─ 문자열 또는 - (stdin)
```

| 선택 방식 | 대상 | 동작 |
|---|---|---|
| `--to` 생략 | 발견된 기기 | 목록에서 선택하고 Enter로 전송 |
| `--to "iPhone"` | 정확하고 유일한 기기 이름 | 자동 발견 결과에서 선택 |
| `--to 192.168.1.20` | 개별 IP 주소 | HTTPS 기본 포트 53317에 직접 탐색 |

기기 이름과 IP는 실제 수신 기기에 맞춰 바꾼다. Tailnet IP도 직접 지정할 수 있으나 연결 가능 조건은 위의 Tailscale 설명을 참고한다.

```sh
localsend-cli send report.pdf photo.jpg ./project-backup
localsend-cli send --to "iPhone" report.pdf
localsend-cli send --to 192.168.1.20 report.pdf
```

복수 파일과 디렉터리를 한 명령에 전달할 수 있다. 디렉터리는 재귀적으로 수집하며 빈 디렉터리 자체는 전송하지 않는다.

### 3. 텍스트와 파이프라인

| 입력 형태 | 예시 |
|---|---|
| 문자열 | `localsend-cli send --to "iPhone" --text "https://localsend.org"` |
| 표준 입력 | `echo "Hello" \| localsend-cli send --to "iPhone" --text -` |

`--text -`는 stdin에서 텍스트를 읽는다. 파일 경로를 열거하는 모드와 구분한다. 큰 텍스트·바이너리 데이터의 제한은 공식 CLI 문서를 확인한다.

### 4. 자동 발견과 IP 연결 점검

- 목록에 기기가 없으면 수신 앱 실행 여부와 같은 LAN에서의 기기 간 연결, OS 로컬 네트워크 권한, AP Isolation 및 방화벽을 확인한다.
- 멀티캐스트 발견만 실패했다면 IP 직접 지정으로 연결을 확인한다. Tailscale에서는 상대의 Tailnet IP로 접근을 시도할 수 있으나 수신 앱의 접근 가능 포트와 Tailnet 정책에 따라 달라진다.
- macOS에서 CLI로 보내기는 되는데 받기만 실패하면 방화벽에서 `localsend-cli`의 들어오는 연결을 확인한다. [수신 TLS 오류 진단 사례](../reference/troubleshooting/2026-12-18-localsend-cli-macos-firewall.md)를 참고한다.

### 5. 수신 대기와 기기 목록

```sh
localsend-cli                              # 수신 대기 (기본 저장 위치: Downloads)
localsend-cli --destination ~/Downloads/inbox  # 저장 위치 지정
```

| 누르는 화면 | 키 | 동작 |
|---|---|---|
| 대기 화면 | `d` | 발견된 기기의 별칭·주소와 페어링된 기기를 표시 |
| 기기 목록 | `p` | 선택한 기기의 페어링을 설정하거나 해제 |
| 수신 요청 | `y` / `n` | 이번 요청을 수락 / 거절 |
| 수신 요청 | `p` | 이번 요청을 수락하고 기기를 페어링 |

페어링하면 **이 CLI가 해당 기기에서 오는 요청을 자동 수락**한다. 연결을 유지하거나 상대 기기의 수락 설정을 바꾸지는 않는다. 신뢰하는 기기에만 사용한다. GUI에서 받을 때의 수신 확인·PIN·저장 위치는 수신 GUI에서 설정한다.

### 6. 브라우저 링크로 받기

대기 화면에서 `w` → `r`을 순서대로 눌러 링크 수신을 켠다. 상대 기기의 브라우저에서 접근 가능한 Mac 주소를 `http://`로 열거나 QR 코드를 스캔해 파일을 업로드한다. 이 주소는 인터넷 공유 링크가 아니며, 상대 기기에서 해당 주소로 직접 접속할 수 있어야 한다. 링크 수신 중에는 암호화가 꺼지므로 신뢰하는 네트워크에서만 사용하고, 완료 후 `w` → `r`로 끈다.

## 생태계 (Ecosystem)

| 유형 | 프로젝트 | 역할 |
|---|---|---|
| Core | [LocalSend](https://github.com/localsend/localsend) | GUI 및 공식 CLI |
| Protocol | [LocalSend Protocol](https://github.com/localsend/protocol) | 상호 호환되는 발견·파일 전송 API 명세 |

공식 플러그인 관리자나 테마 생태계는 확인되지 않아 별도로 분류하지 않는다.

- [공식 CLI 문서](https://github.com/localsend/localsend#command-line-interface) · `localsend-cli --help`
- [LocalSend 공식 사이트](https://localsend.org/)
- [공식 문제 해결 문서](https://github.com/localsend/localsend#troubleshooting)
- [RFC 4541 — IGMP/MLD Snooping Switches](https://datatracker.ietf.org/doc/html/rfc4541)
- [RFC 5771 — IPv4 Multicast Address Assignments](https://datatracker.ietf.org/doc/html/rfc5771)
