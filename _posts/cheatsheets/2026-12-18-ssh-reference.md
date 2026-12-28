---
title: "SSH Cheatsheet"
description: "SSH 접속, agent, config, scp/rsync 기반 원격 작업."
date: "2026-12-18 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["ssh"]
permalink: "/reference/tools/ssh/"
render_with_liquid: false
---

SSH는 서버와 보안 연결을 수립하고, 그 위에서 원격 실행·연결 중계·파일 전송을 제공한다.

## 작동 모델

```text
① 접속 준비 → Key / Agent / Config
       ↓
② 연결 수립 → 직접 / ProxyJump
       │       Transport(서버 인증·암호화)
       │       User Authentication(사용자 인증)
       ↓
③ 연결 활용 → Connection(여러 논리 채널)
       ├─ 원격 실행 → Shell / Command / PTY
       ├─ 연결 중계 → Local / Remote / Dynamic / Agent
       └─ 파일 전송 → SFTP / SCP / rsync

④ 연결 관리 → 상태 확인 / 재사용 / 재접속 / 진단
```

## 1. 접속 준비 — Key · Agent · Config

### Key — 생성과 등록

```text
ssh-keygen → 개인키(로컬) + 공개키
                              └─ ssh-copy-id → 서버 authorized_keys
개인키 → 직접 사용(IdentityFile) / Agent를 통한 서명
```

```sh
ssh-keygen -t ed25519 -C "email" -f ~/.ssh/id_ed25519
ssh-copy-id -i ~/.ssh/id_ed25519.pub user@host
ssh-copy-id -p 2222 user@host
chmod 700 ~/.ssh
chmod 600 ~/.ssh/id_ed25519
```

`-t` 알고리즘, `-b` RSA 키 길이, `-C` 주석, `-f` 저장 경로, `-N` passphrase. 빈 passphrase는 제한된 자동화 전용 키에만 사용한다.

### Agent — 개인키 사용

Agent는 개인키를 보내지 않고 인증용 서명을 수행한다.

```sh
ssh-add -l                    # 등록 키 확인
eval "$(ssh-agent -s)"        # Agent가 없을 때 시작
ssh-add ~/.ssh/id_ed25519     # 추가
ssh-add -d ~/.ssh/id_ed25519  # 특정 키 제거
ssh-add -D                    # 전체 제거
```

macOS(Apple OpenSSH)는 Keychain에 passphrase를 저장할 수 있다. Agent 등록 상태 자체가 재부팅 후 유지되는 것은 아니다.

```sh
ssh-add --apple-use-keychain ~/.ssh/id_ed25519
```

### Config — 접속 설정

```sshconfig
# ~/.ssh/config
Host github.com-personal
  HostName github.com
  User git
  IdentityFile ~/.ssh/id_rsa_github_personal
  IdentitiesOnly yes

Host github.com-work
  HostName github.com
  User git
  IdentityFile ~/.ssh/id_rsa_github_work
  IdentitiesOnly yes

Host bastion
  HostName bastion.example.com
  User ec2-user
  IdentityFile ~/.ssh/id_ed25519

Host internal
  HostName 10.0.1.50
  User ec2-user
  ProxyJump bastion

Host *
  AddKeysToAgent yes
  UseKeychain yes           # Apple OpenSSH 전용
  ServerAliveInterval 60
```

<span id="host-매칭은-정확-일치"></span>
`Host`는 입력한 별칭의 패턴을 매칭하고 `HostName`은 실제 접속 주소를 지정한다. 대부분의 옵션은 첫 값을 사용하므로 구체적인 설정을 앞에 둔다. `IdentityFile`은 누적된다. `IdentitiesOnly yes`는 인증 키 후보를 제한한다.

Git 다중 계정은 SSH 별칭으로 구분한다.

```sh
ssh -T git@github.com-personal
git clone git@github.com-personal:user/repo.git
git remote set-url origin git@github.com-personal:user/repo.git
```

간접 Git 의존성은 필요하면 조직별 URL을 재작성한다.

```sh
git config --global \
  url."ssh://git@github.com-work/example-org/".insteadOf \
  "ssh://git@github.com/example-org/"
```

## 2. 연결 수립 — Connect · Authentication

`ssh [options] [user@]host [command]`

```sh
ssh user@host
ssh -p 2222 -i ~/.ssh/id_ed25519 user@host
ssh internal                         # config 별칭
ssh -J bastion user@target           # 중간 호스트 경유
```

| 단계 | 검증 대상 | 수단 |
|---|---|---|
| Transport | 서버 신원 | Host Key / known_hosts |
| User Authentication | 사용자 신원 | Password / Public Key / Agent |

최초 서버 키 지문은 신뢰할 수 있는 경로로 확인한다. 키 변경 경고를 무조건 삭제하지 않는다. 키 제시 실패가 누적되면 서버의 `MaxAuthTries`에 도달할 수 있다.

ProxyJump는 중간 호스트를 통해 최종 SSH 연결을 수립한다. 최종 서버 인증은 별개이며 로컬 리스닝 포트가 필요 없다.

## 3. 연결 활용

### 원격 실행 — Session

```sh
ssh user@host 'uname -a'       # 원격 명령
ssh -t user@host 'top'         # PTY 요청
ssh -T user@host 'uname -a'    # PTY 금지
```

Session 채널은 Shell·Command·Subsystem(SFTP)을 실행한다.

### 연결 중계 — Forwarding

```text
-L : App → Client:port ═ SSH ═ Server → 고정 목적지
-R : App → Server:port ═ SSH ═ Client → 고정 목적지
-D : App → Client:SOCKS ═ SSH ═ Server → 동적 목적지
-J : SSH Client ═ Jump Host ═ 최종 SSH Server
```

| 옵션 | 리스닝 위치 | 목적지 결정 |
|---|---|---|
| -L [bind:]local:host:port | 로컬 | 사전 지정 |
| -R [bind:]remote:host:port | 원격 | 사전 지정 |
| -D [bind:]local | 로컬 | SOCKS 요청 |
| -J jump | 없음 | 최종 SSH 서버 |

```sh
# Local: 내 PC에서 원격 DB 접근
ssh -N -L 127.0.0.1:15432:localhost:5432 user@dbhost
psql -h 127.0.0.1 -p 15432

# Local: Bastion에서 접근 가능한 내부 웹
ssh -N -L 127.0.0.1:8080:web.internal:80 bastion

# Remote: 원격 서버에서 내 PC의 서비스 접근
ssh -N -R 127.0.0.1:9000:localhost:3000 user@host

# Dynamic: 여러 서비스에 접근
ssh -N -D 127.0.0.1:1080 bastion
curl --socks5-hostname 127.0.0.1:1080 http://web.internal
curl --socks5-hostname 127.0.0.1:1080 http://another.internal
```

-L은 목적지 매핑을 미리 설정하므로 일반 TCP 클라이언트를 그대로 사용한다. -D는 SOCKS CONNECT로 목적지를 전달받는다. 브라우저 등에서 SOCKS5 프록시를 설정해야 하며, OpenSSH -D는 TCP만 중계한다. 1080은 로컬 접수 포트다. `--socks5-hostname`은 원격 이름 해석을 요청한다.

-R은 기본적으로 원격 루프백에 바인딩된다. 외부 공개에는 서버의 GatewayPorts 정책과 방화벽 설정을 확인한다.

```sh
ssh -fN -o ExitOnForwardFailure=yes -L 127.0.0.1:8080:localhost:80 user@host
ssh -A user@host   # Agent Forwarding
```

Agent Forwarding은 원격에서 로컬 Agent의 서명을 요청하는 기능이다. 신뢰하는 호스트에만 허용한다. 단순 경유는 ProxyJump를 우선한다.

### 파일 전송 — SFTP · SCP · rsync

| 도구 | 역할 |
|---|---|
| sftp | 대화형 파일 관리 |
| scp | 파일 복사 |
| rsync | 변경분 동기화 |

```sh
sftp user@host                     # ls / lcd / get / put / exit
scp ./file user@host:/remote/
scp user@host:/remote/file ./
scp -r ./dir user@host:/remote/
scp -P 2222 -i ~/.ssh/key file user@host:/remote/
```

scp: `-P` 포트, `-r` 재귀, `-i` 키, `-C` 압축, `-l` 대역폭 제한(Kbit/s). OpenSSH 9.0부터 기본 프로토콜은 SFTP이며 `-O`는 레거시 SCP를 사용한다.

```sh
rsync -az -e ssh ./src/ user@host:/dst/
rsync -avzP ./src/ user@host:/dst/
rsync -avzn --delete ./src/ user@host:/dst/
rsync -avz --exclude='node_modules' ./src/ user@host:/dst/
```

rsync는 양쪽에 설치한다. `src/`는 내용, `src`는 디렉터리 자체를 복사한다. `-a` 아카이브, `-z` 압축, `-P` 중단 파일 보존·진행률, `-n` 미리보기. 삭제 동기화는 미리 확인한다.

## 4. 연결 관리

| 목적 | 설정·도구 |
|---|---|
| 상태 확인 | ServerAliveInterval / ServerAliveCountMax |
| 연결 재사용 | ControlMaster / ControlPath / ControlPersist |
| 자동 재접속 | autossh |
| 진단 | ssh -G / -vvv / ssh-add -l |

```sshconfig
Host internal
  ServerAliveInterval 30
  ServerAliveCountMax 3
  ControlMaster auto
  ControlPath ~/.ssh/cm-%C
  ControlPersist 5m
  ExitOnForwardFailure yes
```

```sh
ssh -O check internal
ssh -O exit internal
autossh -M 0 -f -N -L 127.0.0.1:5432:localhost:5432 user@dbhost
ssh -G internal                 # 적용 설정
ssh -vvv internal               # 연결·인증 로그
ssh-add -l                      # Agent 키
```

autossh는 비정상 종료된 SSH를 재시작한다. -M 0은 모니터 포트를 사용하지 않으므로 ServerAlive 설정을 활용한다. 인증은 미리 준비한다.

| SSH 옵션 | 의미 |
|---|---|
| -p / -P | 접속 포트 / 설정 태그(지원 버전 확인) |
| -N / -n | 원격 명령 없음 / 표준입력 읽지 않음 |
| -f | 인증 후 백그라운드 |
| -t / -T | PTY 요청 / 금지 |
| -G | 적용 설정 출력 후 종료 |

ExitOnForwardFailure는 포워딩 설정 실패만 감지하며 최종 서비스 응답을 보장하지 않는다.

## 참고

- 공식 명세: [ssh(1)](https://man.openbsd.org/ssh) · [ssh_config(5)](https://man.openbsd.org/ssh_config) · [scp(1)](https://man.openbsd.org/scp) · [rsync(1)](https://download.samba.org/pub/rsync/rsync.1)
- [autossh README](https://www.harding.motd.ca/autossh/README.txt)
- [프록시와 터널링](https://github.com/clang-engineer/peim/blob/main/03-네트워크/_보충학습/프록시와-터널링.md)
- [SSH 서버 접속과 하드닝](https://github.com/clang-engineer/clang-engineer.github.io/blob/main/_posts/linux/2026-07-11-ssh-server-access-hardening.md)
