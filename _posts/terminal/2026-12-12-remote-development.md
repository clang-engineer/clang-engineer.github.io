---
title       : "원격 개발 환경 — 연결과 세션 유지, 환경 이식"
description : "Tailscale, SSH, Mosh, tmux와 xxh의 책임을 구분하고 모바일에서 하나의 개발 환경을 이어 쓰는 구조를 정리한다."
date        : 2026-12-12 11:30:00 +0900
updated     : 2026-12-16 15:41:50 +0900
categories  : [terminal, ssh]
tags        : [tailscale, mesh-vpn, ssh, mosh, tmux, herdr, xxh, remote-development]
pin         : false
hidden      : false
---

여러 기기에서 개발을 이어가는 방법은 설정을 각 기기에 복제하는 것만 있는 것은 아니다. 하나의 개발 호스트에 작업 상태를 유지하고 다른 기기는 터미널 클라이언트로 사용하는 방법도 있다.

## 전체 구조

```text
iPad / iPhone / Laptop
  └─ 터미널 클라이언트
       │ SSH 또는 Mosh
       │ Tailnet을 통한 네트워크 연결
       ▼
개발 호스트
  ├─ SSH 서버 / mosh-server
  └─ tmux / Herdr
       ├─ 편집기
       ├─ AI 코딩 에이전트
       └─ 소스코드와 개발 프로세스
```

| 해결할 문제 | 도구 |
| --- | --- |
| 서로 다른 네트워크의 기기 연결 | Tailscale, NetBird |
| 원격 명령과 터미널 입출력 | SSH, Mosh |
| 접속 종료 후 작업 상태 유지 | tmux, Herdr, Zellij |
| 여러 머신의 설정 관리 | chezmoi |
| 다른 서버에 개인 셸 환경 배포 | xxh |

이들은 같은 문제를 해결하는 경쟁 도구가 아니다. 터미널 입출력의 내부 구조는 [터미널 전체 스택](2026-09-05-tmux-ssh-terminal-stack.md)을 참고한다.

## 네트워크 연결 — Mesh VPN

[Tailscale](https://github.com/tailscale/tailscale)은 WireGuard 기반의 사설 오버레이 네트워크를 구성한다. 인증된 기기끼리 직접 연결하는 것을 우선하며, 직접 연결이 어려우면 암호화된 릴레이를 사용할 수 있다. 일반적인 개인 환경에서는 공유기 포트 포워딩이 필요하지 않다.

제어 서버는 기기 인증과 연결 조율을 담당한다. 실제 데이터 경로와 제어 경로는 구분된다. 동일 계정 로그인은 개인 Tailnet에 기기를 등록하는 한 방법이며 조직에서는 사용자별 접근 정책을 적용할 수 있다.

다른 VPN 솔루션과 Headscale의 관계는 [VPN 기술과 도구 생태계](../network/2026-12-12-vpn-ecosystem.md)를 참고한다.

## 원격 터미널 — SSH와 Mosh

SSH는 원격 실행과 터미널 입출력을 전달한다. [Mosh](https://mosh.org/)는 SSH로 초기 인증과 서버 프로세스 실행을 수행한 뒤 UDP 기반 상태 동기화로 대화형 터미널을 제공한다. 네트워크 전환과 일시적인 단절에 대응하고 입력을 예측해 지연 체감을 줄인다.

Mosh는 SSH의 파일 전송이나 포트 포워딩을 대체하지 않는다. 양쪽에 Mosh 지원이 필요하며 일부 터미널 기능에도 제약이 있다.

```sh
ssh home-mac
tmux attach
# 또는 Mosh 지원 클라이언트에서
mosh home-mac -- tmux new-session -A -s main
```

Mosh가 연결을 복구하는 것과 tmux가 작업 프로세스를 유지하는 것은 별개의 기능이다. 모바일 앱이 종료되어도 호스트의 tmux 서버가 살아 있으면 다시 접속할 수 있다. 호스트 재부팅까지 실행 중인 프로세스가 보존되는 것은 아니다.

## macOS 호스트와 모바일 기기 설정

### 접속 대상 Mac

1. Homebrew로 Mosh와 Tailscale 앱을 설치한다. [dotfiles](https://github.com/clang-engineer/dotfiles)를 사용한다면 패키지 목록에 포함되어 있다.
2. Tailscale 앱에서 로그인하고 VPN 구성 추가를 허용한다. 관리 정책에 따라 기기 승인이 필요할 수 있다.
3. 시스템 설정 → 일반 → 공유 → 원격 로그인을 활성화하고 접속을 허용할 사용자를 제한한다.
4. 필요하면 Fish를 로그인 셸로 선택한다. 기존 셸을 유지해도 SSH와 Mosh를 사용할 수 있다.
5. Mac mini에 무인 접속하려면 시스템 설정 → 에너지 절약(Energy)에서 **디스플레이가 꺼져 있을 때 자동으로 잠자지 않도록 방지**(Prevent automatic sleeping when the display is off)를 켠다. [Tailscale 공식 문서](https://tailscale.com/docs/features/exit-nodes/troubleshooting)에서도 호스트를 계속 깨워 두려면 이 설정을 권장한다. 잠금 화면의 디스플레이 끄기 시간은 그대로 둬도 된다. **네트워크 접근 시 깨우기**는 자동 잠자기 방지와 별개이며, Apple 메뉴에서 직접 잠자기를 선택하면 이 설정을 켜도 Mac은 잠든다.

### 접속 기기

1. iPhone/iPad에 Tailscale과 Termius를 설치한다.
2. 같은 Tailnet에 접근할 수 있는 계정으로 로그인하고 VPN 구성을 허용한다.
3. Termius에 호스트의 Tailscale IP 또는 MagicDNS 이름, macOS 사용자명, SSH 인증 정보를 등록한다. 기본 SSH 포트는 22다.
4. 먼저 SSH 접속을 확인하고, 필요할 때 Use Mosh를 활성화한다.
5. tmux 또는 Herdr에서 작업을 시작하거나 기존 세션에 다시 연결한다.

### 연결 검증

```sh
ssh user@host
ssh user@host 'command -v mosh-server'
```

위 사용자명과 호스트는 예시다. 외출 전에는 Mac의 화면이 꺼진 뒤 휴대폰의 Wi-Fi를 끄고 셀룰러로 전환해 SSH에 다시 접속해 본다. SSH가 실패하면 원격 로그인, 사용자 권한, Tailnet 접근 정책을 확인한다. SSH만 성공하면 Mosh 서버의 PATH와 UDP 통신을 확인한다. Mosh는 기본적으로 UDP 60000~61000 범위에서 포트를 선택한다. Tailnet 내부 접근을 위해 인터넷에 해당 포트를 공개할 필요는 없다.

연결 경로는 Tailscale의 status, ping, netcheck로 진단한다. 모바일 스크롤 문제는 아래 호환성 사례를 참고한다. 회사 장비에서는 관리자 승인과 보안 정책을 먼저 확인한다.

## 선택 설정 — Subnet Router와 Exit Node

기본 SSH/Mosh 접속에는 두 기능 모두 필요하지 않다. 아래는 추가 활용 방법이며 실제 개인 장비에서의 검증은 아직 수행하지 않았다.

### Subnet Router

집 내부의 Tailscale 미설치 장비에 접근할 때 사용한다.

```text
외부 iPad → Tailnet → Mac (Subnet Router) → NAS / 프린터
```

Mac에서 `netstat -rn -f inet`으로 내부 네트워크를 확인한다. 다음은 내부 서브넷이 192.168.0.0/24인 경우의 예시다.

```sh
tailscale set --advertise-routes=192.168.0.0/24
```

[Tailscale 관리 페이지](https://login.tailscale.com/admin/machines)에서 해당 기기의 Edit route settings를 열고 광고한 서브넷을 승인한다. 접근 정책도 허용해야 한다. iOS/iPadOS는 일반적으로 승인된 서브넷 경로를 자동 수락한다. 외부 네트워크에서 NAS 등의 내부 IP로 접속해 확인한다. 접속지와 집의 서브넷이 겹치면 경로 충돌도 확인한다.

### Exit Node

```text
외부 iPad → Tailnet → Mac (Exit Node) → 집 공유기 → 인터넷
```

Mac의 Tailscale 메뉴에서 Run Exit Node를 선택하거나 CLI로 광고한다.

```sh
tailscale set --advertise-exit-node
```

관리 페이지의 Edit route settings에서 Use as exit node를 승인한 뒤 iPad의 Tailscale 앱에서 Exit Node로 해당 Mac을 선택한다. 활성화 전후 [공인 IP](https://ifconfig.me/)를 비교한다. 사용하지 않을 때는 iPad에서 Exit Node 선택을 해제한다.

CLI 사용 가능 여부와 권한은 macOS 앱 배포 방식에 따라 다를 수 있다. 명령을 찾지 못하면 앱의 CLI 설치 안내를 확인한다. 호스트의 전원과 네트워크가 유지되어야 하며, 조직 장비에서는 관리자 승인 없이 서브넷 광고나 인터넷 중계를 활성화하지 않는다.

- [Subnet Router 공식 문서](https://tailscale.com/kb/1019/subnets)
- [Exit Node 공식 문서](https://tailscale.com/kb/1103/exit-nodes)

## 모바일 클라이언트

Mosh 자체는 무료 오픈소스지만 모바일 앱의 가격 정책은 별개다. 다음은 비교 후보이며 현재 무료 기능이나 순위를 확정한 목록은 아니다.

| 앱 | 확인할 항목 |
| --- | --- |
| [Termius](https://termius.com/) | SSH, Mosh 및 무료 플랜 범위 |
| [Blink Shell](https://blink.sh/) | Mosh, 키보드, 기존 구매 권한 |
| [WebSSH](https://webssh.net/) | SSH/Mosh 지원과 구매 방식 |
| [Moshi](https://getmoshi.app/) | 멀티플렉서 및 에이전트 연동 |
| [Shell Drop](https://shelldrop.sh/) | Mosh 및 세션 연동 |

선택할 때는 iPad 외장 키보드, Ctrl/Esc 입력, 터미널 호환성, 네트워크 전환, 재접속과 가격을 확인한다. tmux에서 `set -g mouse on`을 사용하면 터미널 클라이언트가 터치 입력을 마우스 이벤트로 전달하는 경우 페인 선택과 윈도우 전환을 터치로 수행할 수 있다. 앱별 지원 여부와 Herdr의 터치 동작은 실제 확인이 필요하다. 2026-12-12 개인 macOS 호스트에서 Tailscale과 Termius의 SSH/Mosh 접속을 확인했다. Termius 8.2.0을 확인한 환경에서 iPhone과 iPad 모두 Mosh 사용 시 터치 스크롤이 방향키 입력으로 바뀌었고, SSH에서는 정상적으로 동작했다. Herdr 안팎에서 재현되었다. 따라서 평소에는 SSH를 사용하고 네트워크 전환이 잦을 때 Mosh를 선택하는 구성이 합리적이다.

### Mosh의 화면과 입력 호환성

SSH는 터미널 출력 바이트 스트림을 전달하지만 Mosh는 서버의 터미널 화면 상태를 동기화한다. 전체 출력 이력이 보장되지 않으므로 클라이언트 스크롤백과 멀티플렉서의 페인 이력을 구분해야 한다. 별도로 터치 입력이 방향키로 변환되는 호환성 문제도 발생할 수 있다.

```text
동일한 모바일 클라이언트와 호스트
├─ SSH  → SGR 마우스 휠 보고 → Herdr 스크롤
└─ Mosh → 방향키 입력       → 셸 명령 이력 탐색
```

마우스 보고 모드 1000+1006 및 1002+1006을 활성화한 뒤 `/bin/cat -v`로 입력을 비교했다. SSH에서는 휠 이벤트(64/65), Mosh에서는 방향키 시퀀스가 관찰되었다. Atuin의 키 바인딩 변경은 근본 해결책이 아니었다. 정확한 내부 원인과 Termius의 지원되는 우회 방법은 확인하지 못했다. [Mosh PR #1407](https://github.com/mobile-shell/mosh/pull/1407), [PR #1405](https://github.com/mobile-shell/mosh/pull/1405), [Herdr 이슈 #2815](https://github.com/herdrdev/herdr/issues/2815)는 관련 사례이며 동일한 원인으로 확정할 수는 없다.

### macOS의 서버 실행 환경

Mosh는 SSH를 통해 `mosh-server`를 실행한다. Homebrew로 설치한 서버가 비대화형 zsh의 PATH에 없으면 인증 후에도 실행에 실패할 수 있다. 로그인 셸과 대화형 초기화 파일을 구분하고, 필요한 실행 경로를 `.zshenv` 등 적절한 초기화 위치에 설정한다. `--no-init`은 Mosh 클라이언트 옵션이므로 Termius의 서버 실행 명령에 추가하지 않는다.

## 작업 상태와 환경 이식의 차이

한 호스트에 접속하는 방식은 실행 중인 작업을 이어가는 데 적합하다. 반면 여러 서버에서 같은 설정과 도구를 쓰려면 chezmoi 또는 xxh가 필요하다. [xxh의 원격 셸 환경 이식](2026-12-01-xxh-portable-remote-shell.md)은 후자의 문제를 다룬다.

호스트는 전원과 네트워크가 유지되어야 하고 원격 접속 서비스가 실행 중이어야 한다.

## 보안 경계

암호화된 네트워크가 조직에서 승인한 네트워크라는 뜻은 아니다. 비인가 VPN은 기존 인바운드 차단 정책만으로 통제하기 어려운 별도 통신 경로를 만들 수 있다. 내부망 전체가 기본 설치만으로 공개되는 것은 아니지만 라우팅과 서비스 설정에 따라 접근 범위가 넓어질 수 있다.

개인 소유 장비와 승인된 환경에서만 구성하고, 조직이나 고객의 보안망에서는 관리자 승인과 접근 정책을 우선한다. 계정 MFA, 기기 승인, 최소 권한, SSH 인증 및 호스트 방화벽도 함께 검토한다. [SSH 접근 보안](../linux/2026-07-11-ssh-server-access-hardening.md)을 참고한다.

## 참고

- [Tailscale 문서](https://tailscale.com/kb)
- [Tailscale 한국어 소개](https://daleseo.com/tailscale/)
- [Mosh 공식 문서](https://mosh.org/)
- [tmux](https://github.com/tmux/tmux)
