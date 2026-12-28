---
title: "SSH Cheatsheet"
description: "SSH 접속, agent, config, scp/rsync 기반 원격 작업."
date: "2026-12-18 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["ssh"]
permalink: "/reference/tools/ssh/"
render_with_liquid: false
---

> SSH 키·`~/.ssh/config`·SCP/rsync·포트 포워딩·점프 호스트. macOS Keychain 통합 포함.

## 작동 모델과 명령 계열

```text
SSH Client                          SSH Server
  │ 설정 선택 [2]                      │
  │ Host / User / Port / ProxyJump     │
  ├──── Transport ────────────────────┤
  │ 키 교환·서버 인증·암호화 [1]         │
  ├──── User Authentication ──────────┤
  │ 개인키·Agent·비밀번호 [1]           │
  └──── Connection ───────────────────┘
        하나의 보안 연결, 여러 논리 채널
        ├─ Session [3] → Shell / Command / Subsystem(SFTP)
        ├─ TCP Forwarding [4] → -L / -R / -D
        └─ Agent Forwarding [4] → 원격에서 로컬 Agent 사용

파일 전송 [5] : SFTP / scp / rsync over SSH
연결 관리 [6] : Keepalive / ControlMaster / autossh
진단 [7]      : 설정 → 연결 → 인증 → 채널·서비스
```

Transport는 통신 보호, User Authentication은 사용자 검증, Connection은 채널 다중화를 담당한다. 파일 전송은 Session 채널의 Subsystem 또는 원격 명령을 이용한다. ProxyJump는 최종 서버에 도달하기 위한 접속 경로다.

`ssh-keygen`은 키 생성, `ssh-copy-id`는 공개키 등록, `ssh`는 접속, `scp`는 복사, `rsync -e ssh`는 SSH를 통한 파일 동기화다. 키 생성과 Agent 등록은 별개다. Agent는 개인키를 서버에 보내지 않고 인증용 서명을 수행한다.

## 1. 인증 — Key · Agent · Server

```text
인증
├─ 서버 인증 → Host Key / known_hosts
└─ 사용자 인증
   ├─ Password
   └─ Public Key
      ├─ 키 생성 → ssh-keygen
      ├─ 공개키 등록 → authorized_keys
      └─ 개인키 사용 → IdentityFile / Agent
```

키 생성·공개키 등록·Agent 등록은 별개다. Agent 없이도 개인키로 인증할 수 있다.
최초 접속 시 서버 키 지문을 신뢰할 수 있는 별도 경로로 확인한다. `known_hosts` 변경 경고는 무조건 삭제해서 넘기지 않는다.

### Agent — 개인키 사용

```sh
ssh-add -l                     # 현재 셸에서 agent 접근·등록 키 확인
eval "$(ssh-agent -s)"         # agent에 연결할 수 없을 때만 시작
ssh-add ~/.ssh/id_ed25519      # 키 추가
ssh-add -D                     # 모든 키 삭제
ssh-add -d ~/.ssh/id_ed25519   # 특정 키 삭제
```

**인증 키 선택이 중요하다.** 키 제시 순서는 설정과 agent에 좌우되며 `ssh-add -l` 출력 순서와 같다고 단정하지 않는다. 실패 누적으로 서버의 `MaxAuthTries` 한도에 도달하면 접속이 끊긴다.

### macOS Keychain (재부팅 후에도 유지)

Apple 제공 OpenSSH 기준. 저장되는 것은 passphrase이며, agent 프로세스나 등록 상태가 재부팅을 넘어 유지되는 것은 아니다.

```sh
ssh-add --apple-use-keychain ~/.ssh/id_rsa_github_personal
```

```sshconfig
# ~/.ssh/config 맨 끝 — 아래의 개별 Host 설정보다 뒤에 배치
Host *
  AddKeysToAgent yes
  UseKeychain yes
  ServerAliveInterval 60
```

### 키 생성과 공개키 등록

```sh
ssh-keygen -t ed25519 -C "email" -f ~/.ssh/id_ed25519

# 서버 ~/.ssh/authorized_keys에 공개키 추가 (한 줄)
ssh-copy-id user@host
ssh-copy-id -i ~/.ssh/id_ed25519.pub user@host                # 키 지정
ssh-copy-id -p 2222 user@host                                  # 비표준 포트
```

| 옵션 | 의미 |
|---|---|
| `-t` | 알고리즘 (`ed25519` 권장, 또는 `rsa`) |
| `-b 4096` | RSA 키 길이 (비트) |
| `-C "email"` | 주석 (키 식별용) |
| `-f path` | 저장 경로 |
| `-N ""` | 빈 passphrase (무인 자동화 등 필요한 경우에만) |

기본은 passphrase를 설정한다. 무인 자동화 때문에 빈 passphrase가 꼭 필요하면 해당 키를
별도로 만들고 서버 측 명령·접속 원본·포트 포워딩 권한을 최소화한다.

```sh
chmod 700 ~/.ssh
chmod 600 ~/.ssh/id_ed25519

# ssh-copy-id가 없을 때
cat ~/.ssh/id_ed25519.pub | ssh user@host \
  'umask 077; mkdir -p ~/.ssh; cat >> ~/.ssh/authorized_keys; chmod 600 ~/.ssh/authorized_keys'
```

## 2. 접속 대상 선택 — Host · Config · Jump

```text
접속 대상
├─ 설정 선택 → Host / Match / User / Port / IdentityFile
├─ 실제 목적지 → HostName
└─ 연결 경로 → 직접 / ProxyJump
```

`~/.ssh/config`는 별칭과 접속 옵션을 묶는다. Git도 SSH 별칭을 사용한다.

### 자주 헷갈리는 옵션

`ssh [옵션] [user@]host [명령]` — 대소문자를 구분하며, 값을 받는 옵션은 인자를 붙인다.

```sh
ssh user@host                 # 원격 셸
ssh user@host 'uname -a'      # 원격 명령
ssh -J bastion user@target    # 점프 호스트 경유
```

| 옵션 | 의미 |
|---|---|
| `-G` | `Host`·`Match`를 평가한 최종 설정 출력 후 종료. 접속 테스트는 아님 |
| `-p 2222` / `-P work` | 소문자는 접속 포트, 대문자는 설정 태그 (`Match tagged work`). `scp -P`는 포트 |
| `-N` / `-n` | 원격 명령 실행 안 함 / 표준입력 읽지 않음 |
| `-f` | 인증 후 백그라운드로 전환 (`-n` 포함) |
| `-T` / `-t` | 가상 터미널 할당 금지 / 요청 |

`ssh -G -P work myhost`로 태그 적용 결과를 확인한다. 구버전의 `-P` 지원 여부는 로컬 `man ssh` 확인.
`-G`는 출력 후 종료하므로 `-N`·`-f`와 조합해도 터널을 시작하지 않는다.

### ~/.ssh/config

```sshconfig
Host github.com-personal
  HostName github.com
  User git
  IdentityFile ~/.ssh/id_rsa_github_personal
  IdentitiesOnly yes        # 설정된 키로 후보 제한

Host github.com-work
  HostName github.com
  User git
  IdentityFile ~/.ssh/id_rsa_github_work
  IdentitiesOnly yes

Host bastion
  HostName bastion.example.com
  User ec2-user
  IdentityFile ~/.ssh/id_ed25519
  ServerAliveInterval 60

Host internal
  HostName 10.0.1.50
  User ec2-user
  ProxyJump bastion         # bastion 경유
```

<span id="host-매칭은-정확-일치"></span>
### Host 매칭과 설정 우선순위

`Host`는 입력한 별칭에 대한 패턴 매칭이다 (`*`, `?`, `!` 지원). 별칭을 `HostName`으로 바꿨다고 다른 별칭 블록이 적용되지는 않는다.
대부분의 옵션은 **먼저 얻은 값**을 사용하므로 구체적인 블록을 앞에, `Host *` 기본값을 뒤에 둔다. `IdentityFile`은 예외로 누적된다.

```sh
ssh -T git@github.com           # 위 personal/work 블록은 적용되지 않음
ssh -T git@github.com-personal  # personal 블록 적용
```

### 다중 계정 함정

`IdentitiesOnly yes`가 없으면 agent의 다른 키도 후보가 되어 의도와 다른 계정으로 인증될 수 있다. 이 옵션도 여러 `IdentityFile`을 하나로 줄이지는 않는다.

```sh
ssh -vT git@github.com 2>&1 | grep "Offering public key"   # 어떤 키 제공되는지
```

### Git remote에 적용

```sh
git remote set-url origin git@github.com-personal:user/repo.git
git clone git@github.com-personal:user/repo.git
```

### 간접 Git 의존성에서 계정 별칭 강제

`npm install` 같은 도구가 private Git 의존성을 `ssh://git@github.com/example-org/package.git`으로 clone하면 기본 `github.com` 계정이 선택된다. 원본 저장소의 local config는 도구가 임시 디렉터리에서 실행한 clone에 적용되지 않는다.

```sh
# 일회성: npm의 Git 하위 프로세스에만 URL rewrite 전달
GIT_CONFIG_COUNT=1 \
GIT_CONFIG_KEY_0='url.ssh://git@github.com-work/example-org/.insteadOf' \
GIT_CONFIG_VALUE_0='ssh://git@github.com/example-org/' \
npm install

# 영구: 해당 조직 URL만 업무 계정 별칭으로 rewrite
git config --global \
  url."ssh://git@github.com-work/example-org/".insteadOf \
  "ssh://git@github.com/example-org/"
```

`insteadOf`는 문자 그대로 "대신에"라는 뜻으로, 뒤 URL로 시작하는 Git 주소를 앞 URL로 바꾼다. 계정 혼선을 막으려면 `github.com` 전체가 아니라 조직 경로까지 좁힌다.

## 3. 세션 — Shell · Command · PTY

Session 채널은 Shell·Command·Subsystem을 실행한다. PTY는 대화형 터미널 환경을 제공한다.

```sh
ssh user@host                 # 대화형 셸
ssh user@host 'uname -a'      # 원격 명령
ssh -t user@host 'top'        # PTY 요청
ssh -T user@host 'uname -a'   # PTY 할당 금지
```

`-N`은 원격 명령을 실행하지 않고 포워딩 등에 연결을 사용한다.

## 4. 연결 중계 — Tunnel · Forwarding

```text
연결 중계
├─ TCP Forwarding
│  ├─ 리스닝 위치 → Local(-L, -D) / Remote(-R)
│  └─ 목적지 결정 → 고정(-L, 일반 -R) / 동적(-D, SOCKS)
├─ ProxyJump(-J) → 최종 SSH 연결 중계
└─ Agent Forwarding(-A) → 인증용 서명 요청 중계
```

포워딩의 핵심은 리스닝 위치와 목적지 결정 방식이다.

### 포트 포워딩 (터널링)

```text
-L : App → Client:listen ═ SSH ═ Server → 고정 Target
-R : App → Server:listen ═ SSH ═ Client → 고정 Target
-D : App → Client:SOCKS  ═ SSH ═ Server → 동적 Target
-J : SSH Client ═ Jump Host ═ 최종 SSH Server
```

-L과 일반적인 -R은 설정에서 목적지를 결정한다. -D는 애플리케이션이 SOCKS 요청으로 연결마다 목적지를 전달한다. 모두 SSH 연결 자체는 클라이언트에서 서버로 시작한다.

| 옵션 | 의미 | 예 |
|---|---|---|
| `-L local:host:port` | **로컬** 포트로 들어오는 트래픽을 **원격에서** `host:port`로 전달 | DB·내부 서비스 접속 |
| `-R remote:host:port` | **원격** 포트로 들어오는 트래픽을 **로컬에서** `host:port`로 전달 | 로컬 개발 서버 노출 |
| `-D local` | 로컬에 **SOCKS 프록시** 띄우기 | SOCKS를 사용하는 앱의 TCP 연결 중계 |

```sh
# 로컬 5432 → 원격 서버의 DB
ssh -N -L 127.0.0.1:5432:localhost:5432 user@dbhost
psql -h 127.0.0.1 -p 5432      # 별도의 로컬 터미널에서 실행

# 로컬 8080 → 내부망 web 서비스 (포워딩은 bastion 기준 해석)
ssh -N -L 127.0.0.1:8080:web.internal:80 bastion

# 원격 서버의 loopback 9000 → 로컬 3000 (외부 공개 아님)
ssh -N -R 127.0.0.1:9000:localhost:3000 user@host

# SOCKS 프록시 (브라우저에서 127.0.0.1:1080 SOCKS5 지정)
ssh -fN -D 127.0.0.1:1080 user@host

# 터널만 백그라운드로 (로컬 포트는 이 컴퓨터에서만 접근)
ssh -fN -o ExitOnForwardFailure=yes -L 127.0.0.1:8080:localhost:80 user@host
```

`-R` 예제는 서버의 기본 `GatewayPorts no` 기준이다. 외부 공개는 서버의 `GatewayPorts clientspecified`와
명시적인 공개 bind 주소·방화벽 허용이 필요하다. `GatewayPorts yes`는 wildcard 바인딩을 강제하므로 주의한다.

`-N`만 쓰면 포그라운드라 `Ctrl-C`로 종료한다. `&`는 셸이 즉시 백그라운드로 보내므로
인증 입력이 필요할 때는 `-f`가 편하다. `-f`는 자동 재접속이나 원격 작업의 데몬화를 뜻하지 않는다.
`ExitOnForwardFailure`는 포워딩 설정 실패를 잡지만, 최종 웹·DB 서비스의 응답까지 보장하지 않는다.

### Dynamic Forwarding — SOCKS

```sh
ssh -N -D 127.0.0.1:1080 bastion
curl --socks5-hostname 127.0.0.1:1080 http://web.internal
curl --socks5-hostname 127.0.0.1:1080 http://another.internal
```

-L은 목적지를 미리 지정하므로 일반 TCP 연결을 받는다. -D는 SOCKS CONNECT로 목적지 주소·포트를 전달받는다. 연결 후에는 응용 데이터를 중계한다. 1080은 로컬 리스닝 포트이며 SSH·최종 서비스 포트와 독립적이다.

브라우저 등에서 SOCKS5 프록시를 지정하거나 시스템 프록시 설정을 따르는 앱을 사용한다. `--socks5-hostname`은 원격 측 이름 해석을 요청한다. OpenSSH -D는 TCP 연결만 중계하며 VPN처럼 IP 라우팅 전체를 변경하지 않는다.

### ProxyJump — SSH 접속 중계

```sh
ssh -J bastion user@internal
# 유사한 결과를 LocalForward로 얻으려면 두 단계 필요
ssh -N -L 127.0.0.1:2222:internal:22 bastion
ssh -p 2222 user@localhost    # 별도 터미널
```

-J는 별도 로컬 리스닝 포트 없이 최종 SSH 연결을 중계한다. 최종 서버의 호스트 키와 사용자 인증은 별도로 확인한다.

### Agent Forwarding

```sh
ssh -A user@host
```

원격 프로세스가 전달된 Agent 소켓을 통해 로컬 Agent에 서명을 요청할 수 있다. 개인키 파일을 복사하지 않지만 원격 호스트의 권한 있는 사용자가 Agent를 악용할 수 있으므로 신뢰하는 호스트에만 허용한다. 단순 경유 접속에는 ProxyJump를 우선 고려한다.

## 5. 파일 전송 — SFTP · SCP · rsync

```text
파일 전송
├─ SFTP → 대화형 파일 관리
├─ SCP → 파일 복사
└─ rsync → 변경분 동기화
```

SFTP·SCP는 SSH 기반 파일 전송, rsync는 SSH를 전송 경로로 활용할 수 있는 동기화 도구다.

### SFTP — 파일 전송 Subsystem

```sh
sftp user@host
# SFTP 프롬프트
# ls / lcd / get file / put file / exit
```

SFTP는 SSH 위에서 파일 조회·전송·관리를 제공하는 프로토콜이다.

### SCP — SSH 채널 위 파일 복사

```sh
scp ./local user@host:/remote/path/        # 로컬 → 원격
scp user@host:/remote/file ./              # 원격 → 로컬
scp -r ./localdir user@host:/remote/       # 디렉토리 재귀
scp -P 2222 file user@host:/path/          # 포트 (대문자 P, ssh -p와 다름)
scp -i ~/.ssh/key file user@host:/path/    # 키 지정
```

| 옵션 | 의미 |
|---|---|
| `-P {port}` | SSH 포트 (대문자) |
| `-r` | 디렉토리 재귀 |
| `-i {keyfile}` | 개인키 |
| `-C` | 전송 중 압축 |
| `-l {Kbit/s}` | 대역폭 제한 |
| `-v` / `-q` | 디버그 / 진행률 숨김 |

### OpenSSH 8.x+ 노트

- OpenSSH 8.0의 권고는 **레거시 SCP 프로토콜**에 대한 것이다. `scp` 명령은 9.0부터 기본적으로 SFTP를 사용하며, `-O`는 레거시 프로토콜을 강제한다.

### rsync — 큰 디렉토리·재전송

양쪽에 rsync가 필요하다. `src/`는 디렉터리 **내용**, `src`는 디렉터리 자체를 복사한다.

```sh
rsync -az -e ssh ./src/ user@host:/dst/         # 압축 + 아카이브 모드
rsync -avzP ./src/ user@host:/dst/             # 진행률 + 중단 파일 보존
rsync -avzn --delete ./src/ user@host:/dst/    # 삭제 포함 미리보기; 확인 후 -n 제거
rsync -avz --exclude='node_modules' ./src/ user@host:/dst/
```

기본은 크기·수정 시간으로 변경 파일을 고르고, 원격 전송에서는 기존 파일과의 차이를 활용한다.
`-P`는 `--partial --progress`이며 중단 파일을 다음 실행에 재활용한다. 자동 재시도 옵션은 아니다.

## 6. 연결 관리 — Keepalive · Multiplexing · autossh

```text
연결 관리
├─ 상태 확인 → ServerAliveInterval / ServerAliveCountMax
├─ 연결 재사용 → ControlMaster / ControlPath / ControlPersist
└─ 자동 재접속 → autossh
```

### 연결 재사용

```sshconfig
Host internal
  ControlMaster auto
  ControlPath ~/.ssh/cm-%C
  ControlPersist 5m
```

동일한 제어 소켓을 사용하는 후속 SSH 접속은 기존 연결에 채널을 추가할 수 있다.

```sh
ssh -O check internal
ssh -O exit internal
```

ServerAliveInterval·ServerAliveCountMax는 응답 없는 연결을 감지한다. 자동 재접속은 별도 기능이다.

### 영속 터널 (autossh)

SSH 비정상 종료 시 재시작한다. `autossh -f`는 `ssh -f`와 달리 **인증 전에** 백그라운드로 가므로, 호스트 키 확인과 키/agent 인증을 먼저 준비한다.

```sh
brew install autossh
autossh -M 0 -f -N -L 127.0.0.1:5432:localhost:5432 user@dbhost
```

- `-M 0` 모니터 포트 안 씀 (대신 `ServerAlive*` 사용 — `~/.ssh/config`):

```sshconfig
Host dbhost
  ServerAliveInterval 30
  ServerAliveCountMax 3
  ExitOnForwardFailure yes   # 포워딩 실패 시 즉시 종료 → autossh가 재시도
```

## 7. 진단 — 호스트·키·경로 확인

```sh
ssh -G myhost | grep -Ei '^(hostname|user|identityfile|identitiesonly) ' # 적용 설정
ssh-add -l        # Agent에 등록된 키
ssh -vvv myhost   # 인증·연결 상세 로그
```

**확인 순서:** `Host`·적용 설정 → 네트워크·서버 키 확인 → 사용자 키·agent·서버 인증 정책 → 터널 리스너·최종 서비스.

## 참고

- 개념 심화: [프록시와 터널링](https://github.com/clang-engineer/peim/blob/main/03-네트워크/_보충학습/프록시와-터널링.md)

- 공식 명세: [ssh(1)](https://man.openbsd.org/ssh) · [ssh_config(5)](https://man.openbsd.org/ssh_config) · [scp(1)](https://man.openbsd.org/scp) · [rsync(1)](https://download.samba.org/pub/rsync/rsync.1)
- 연결 재사용·고급 설정: `ControlMaster`, `ControlPersist`, `Include`, `Match`
- 자동 재접속: [autossh README](https://www.harding.motd.ca/autossh/README.txt)
- 심화: [SSH 서버 접속과 하드닝](https://github.com/clang-engineer/clang-engineer.github.io/blob/main/_posts/linux/2026-07-11-ssh-server-access-hardening.md)
