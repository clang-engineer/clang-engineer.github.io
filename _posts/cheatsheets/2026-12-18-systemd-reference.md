---
title: "systemd & journalctl Cheatsheet"
description: "시스템·사용자 서비스의 관리 구조와 XDG_RUNTIME_DIR·linger의 관계부터 서비스·타이머 제어, journalctl 로그 조회까지 정리합니다."
date: "2026-12-18 00:00:00 +0900"
updated: "2026-12-21"
categories: ["reference", "cheatsheet"]
tags: ["systemd"]
permalink: "/reference/tools/systemd/"
render_with_liquid: false
---

> Linux 서비스/타이머/로그의 표준. 부팅·자동시작·재시작 정책·로그 조회 한 곳.

## 관리 대상과 상태

```text
Unit 정의 (.service / .timer) [1]
        │ daemon-reload : Manager가 정의 다시 읽음
        ▼
systemd Manager
   ├─ Service Unit ── start/stop ──> 프로세스 상태 [2]
   │       ▲
   │       └── Timer Unit ── 일정 도달 ── 활성화 [3]
   └─ enable/disable : 부팅·타깃과의 연결 설정 [2]

실행 결과·로그 ──> Journal ── journalctl 조회 [4]
```
**start와 enable은 다르다.** `start`는 지금 실행하고, `enable`은 자동 시작 연결을 설정한다. `daemon-reload`는 Unit 정의를 다시 읽지만 서비스를 재시작하지 않는다.

```sh
systemctl start app.service
systemctl enable app.service
systemctl status app.service
journalctl -u app.service -f  # -u: unit, -f: follow
```

Timer는 일정에 따라 연결된 Service를 활성화하는 별도 Unit이다. **enable은 지금 실행한다는 뜻이 아니고, daemon-reload는 재시작이 아니다.** `systemctl`은 Unit을 제어하고 `journalctl`은 기록을 읽는다.

## 1. Unit 정의 — 파일과 우선순위

systemd는 실행 프로세스의 수명 주기(시작·실패·재시작·부팅 등록)를 선언적으로 관리한다. 시스템 전체의 PID 1 manager와 사용자별 `systemd --user` manager가 있으며, 관리 명령은 각각 `systemctl`과 `systemctl --user`다.

Unit은 서비스·타이머 등의 **선언된 관리 대상**이다. 파일을 수정했다면 `daemon-reload`로 정의를 다시 읽게 하고, 실제 서비스 실행 상태는 별도로 관리한다.

### 서비스 파일 위치

### 시스템 유닛 (우선순위 높은 순)

| 경로 | 용도 |
|------|------|
| `/etc/systemd/system/` | 관리자가 직접 정의/오버라이드 |
| `/run/systemd/system/` | 런타임 유닛 (재부팅 시 사라짐) |
| `/usr/lib/systemd/system/` | 패키지 매니저가 설치하는 벤더 기본값 |

### 사용자 유닛 (우선순위 높은 순)

| 경로 | 용도 |
|------|------|
| `~/.config/systemd/user/` | 해당 사용자만 |
| `/etc/systemd/user/` | 모든 사용자 대상 (관리자 설정) |
| `/usr/lib/systemd/user/` | 패키지 제공 사용자 유닛 |

### 서비스 파일 구조

```ini
[Unit]
Description=Service Description
After=network.target

[Service]
ExecStart=/home/{username}/{path_to_script}
WorkingDirectory=/home/{username}
User={username}
Group={groupname}
Restart=on-failure
Environment=NODE_ENV=production

[Install]
WantedBy=multi-user.target
```

| Section / 속성 | 의미 |
|---|---|
| `[Unit]`, `After=` | 다른 Unit과의 순서. `Wants=`·`Requires=`와 별개 |
| `[Service]`, `ExecStart=` | 실행 대상과 실행 방식. 절대경로 또는 표준 검색 경로의 단순 파일명 |
| `User=`, `Group=` | 시스템 서비스의 실행 계정. 필요 이상의 root 권한을 피한다 |
| `Restart=`, `RestartSec=` | 실패 시 재시작 등 정책과 지연. start-limit과 함께 검토 |
| `[Install]`, `WantedBy=` | enable 시 연결될 target |

`After=network.target`은 네트워크가 실제 준비되었음을 보장하지 않는다. 필요하면 `Wants=network-online.target`과 `After=network-online.target`, 배포판의 wait-online 구성을 함께 검토한다. `ExecStart=`는 interactive shell의 PATH를 그대로 사용하지 않는다. `systemd-path search-binaries-default`로 기본 경로를 확인할 수 있다.

## 2. Unit 상태 — systemctl

`start`·`stop`은 **지금 실행**, `enable`·`disable`은 **자동 시작 연결**, `status`는 **관찰**이다.

### 대표 명령

| 명령어 | 설명 |
|--------|------|
| `systemctl start <service>` | 서비스 시작 |
| `systemctl stop <service>` | 서비스 종료 |
| `systemctl restart <service>` | 서비스 재시작 |
| `systemctl status <service>` | 서비스 상태 확인 |
| `systemctl enable <service>` | 부팅 시 자동 시작 |
| `systemctl disable <service>` | 자동 시작 해제 |
| `systemctl daemon-reload` | 서비스 파일 변경 시 데몬 리로드 |
| `systemctl reload <service>` | 서비스가 지원하는 설정 재로딩 |
| `systemctl is-active <service>` | 현재 활성 상태 |
| `systemctl --failed` | 실패한 Unit 목록 |
| `systemctl is-enabled <service>` | 자동 시작 여부 확인 |
| `systemctl reset-failed` | 실패한 서비스 상태 초기화 |

> 사용자 서비스: `systemctl --user start myapp.service`

`enable --now`는 등록과 시작을, `disable --now`는 등록 해제와 종료를 함께 수행한다. `daemon-reload`는 manager의 Unit 정의 갱신이고, 서비스 `reload`는 해당 서비스가 정의한 재로딩 기능이다. 지원하지 않으면 restart가 필요한지 확인한다.

### 사용자 manager와 세션

#### 시스템 manager → 사용자 manager → 앱

systemd 기반 Linux는 시스템 manager와 사용자별 manager를 함께 운영할 수 있다. 아래는 **관리 관계**이며, Unit을 별도의 프로세스로 그린 것이 아니다. UID `1000`은 예시다.

```text
시스템 systemd (PID 1)
   ├─ 시스템 서비스들의 프로세스를 관리
   └─ user@1000.service로 사용자 manager를 관리
         └─ systemd --user 프로세스
               └─ myapp.service 정의에 따라 앱 프로세스를 관리

systemctl        → 시스템 manager에 제어 요청
systemctl --user → 현재 사용자의 manager에 제어 요청
```

이것은 사용자 서비스를 운영하는 표준적인 구조지만 모든 서버 앱이 사용자 서비스인 것은 아니다.

| 구분 | 시스템 서비스 | 사용자 서비스 |
|---|---|---|
| 관리 주체 | 시스템 manager (PID 1) | 해당 계정의 `systemd --user` |
| 직접 작성하는 정의의 대표 경로 | `/etc/systemd/system/` | `~/.config/systemd/user/` |
| 실행 계정 | `User=`로 지정 가능 | 일반적으로 manager 소유 사용자 |
| 일반적인 enable 연결 대상 | `multi-user.target` | 사용자 manager의 `default.target` |
| 선택 기준 | 관리자가 중앙에서 관리하는 서버 데몬 | 계정이 자기 서비스를 직접 배포·제어 |

시스템 서비스도 `User=appuser`로 일반 계정 권한으로 실행할 수 있다. 두 방식의 차이는 단순히 root 권한 여부가 아니라 **어느 manager가 서비스를 관리하는가**다. 사용자 Unit에는 보통 `User=`를 쓰지 않는다.

#### `.config`는 영구 설정, `/run/user`는 런타임 자원

| 항목 | 역할 | 수명·범위 |
|---|---|---|
| `~/.config/systemd/user/myapp.service` | 무엇을 어떻게 실행할지 정의 | 사용자의 영구 설정 파일 |
| `/run/user/<UID>/` | 사용자별 소켓·PID 파일 등 런타임 자원 | 재부팅을 넘어 보존하는 저장소가 아님 |
| `$XDG_RUNTIME_DIR` | 현재 셸·도구에 위 런타임 경로를 알려줌 | 환경변수이며 서비스 정의가 아님 |

`~/.config`는 XDG 규약의 사용자 설정 기본 경로다. `XDG_CONFIG_HOME`이 설정돼 있으면 사용자 유닛 경로도 그 아래 `systemd/user/`를 사용한다. 파일을 이곳에 둔다고 보안 샌드박스가 생기는 것은 아니며, 같은 계정의 서비스는 기본적으로 그 계정의 접근 권한을 공유한다.

`systemctl --user`는 사용자 manager의 제어 소켓·사용자 D-Bus 등 로컬 통신 경로를 이용한다. 정상 로그인에서는 보통 PAM(로그인 세션 초기화 체계)의 `pam_systemd`가 런타임 디렉터리와 환경을 준비한다. 반면 `su`로 계정만 전환하면 대상 사용자의 `XDG_RUNTIME_DIR`가 설정되지 않을 수 있어 `Failed to connect to bus` 같은 오류가 발생한다.

**대상 사용자로 전환한 상태에서** UID와 기존 소켓을 확인하고, 경로가 누락됐을 때 다음처럼 진단한다.

```sh
id -u
export XDG_RUNTIME_DIR="/run/user/$(id -u)"
ls -ld "$XDG_RUNTIME_DIR"
ls -l "$XDG_RUNTIME_DIR/bus"

# 사용자 D-Bus 주소가 필요한 경우
export DBUS_SESSION_BUS_ADDRESS="unix:path=$XDG_RUNTIME_DIR/bus"
systemctl --user status myapp.service
journalctl --user -u myapp.service -f
```

**`export`는 경로를 알려줄 뿐 사용자 manager를 시작하거나 권한을 부여하지 않는다.** 디렉터리·manager·소켓 자체가 없다면 변수만 설정해도 해결되지 않는다. `/run/user/<UID>`를 임의로 만들거나 다른 사용자의 경로를 지정해 우회하지 말고 로그인 세션과 `user@<UID>.service` 상태를 확인한다. root의 `systemctl --user`도 자동으로 다른 계정의 manager를 제어하지 않는다.

또한 셸에서 `export`한 값이 이미 실행 중인 manager나 그 서비스에 모두 자동 전달되지는 않는다. 앱에 필요한 값은 Unit의 `Environment=`·`EnvironmentFile=` 등으로 명시한다. 관리자 조회는 저널 읽기 권한이 있을 때 `journalctl _SYSTEMD_USER_UNIT=myapp.service`로 가능하며, 사용자 구분이 필요하면 `_UID=<UID>`를 함께 지정한다.

로그인하지 않은 상태에서도 manager를 유지하는 설정은 아래의 **linger**이며, 런타임 경로 지정과 별개의 역할이다.

### 서비스 삭제

서비스가 실제로 이 경로의 **관리자 정의 Unit**인지 먼저 확인한다. 패키지 소유 Unit을 임의로 삭제하지 않는다. 시스템 Unit 수정에는 관리자 권한이 필요하다.

```bash
# 시스템 서비스
systemctl stop <service>
systemctl disable <service>
sudo rm /etc/systemd/system/<service>.service
systemctl daemon-reload
systemctl reset-failed

# 사용자 서비스
systemctl --user stop <service>
systemctl --user disable <service>
rm ~/.config/systemd/user/<service>.service
systemctl --user daemon-reload
systemctl --user reset-failed
```

### 사용자 서비스 유지 (로그아웃 후에도)

linger는 사용자의 **로그인 세션과 manager의 수명을 분리**한다. 활성화하면 해당 사용자 manager를 부팅 시 시작하고, 마지막 로그아웃 뒤에도 유지한다. 비활성 상태에서는 일반적으로 로그인에 따라 manager가 시작되고 마지막 세션 종료 후 정지 대상이 된다. 실제 종료 시점은 logind 정책·지연 설정 등에 따라 달라질 수 있다.

```bash
# 관리자: 대상 사용자 manager를 로그인 없이도 유지
sudo loginctl enable-linger {username}
loginctl show-user {username} -p Linger
```

| 조작 | 바뀌는 대상·결과 |
|---|---|
| `loginctl enable-linger {username}` | 사용자 manager의 수명: 부팅 시 시작·로그아웃 후 유지 |
| `systemctl --user enable myapp.service` | 앱의 자동 시작 연결: 보통 사용자 `default.target`에 연결 |
| `systemctl --user start myapp.service` | 앱의 현재 실행 상태: 지금 시작 |

따라서 **linger만으로 모든 사용자 서비스가 자동 시작되는 것은 아니다.** 아래는 `WantedBy=default.target`인 서비스가 있고, 사용자 manager에 접근 가능한 상태에서 대상 사용자로 실행하는 예다.

```sh
systemctl --user enable --now myapp.service
systemctl --user is-enabled myapp.service
systemctl --user is-active myapp.service
```

linger와 enable이 함께 설정되면 로그인 없이 부팅 시 서비스를 시작하도록 구성할 수 있다. 다만 사용자 manager를 새로 시작할 때는 이미 enabled 상태인 다른 사용자 서비스도 실행될 수 있으므로 등록 상태를 먼저 확인한다. 설정 확인과 실제 재부팅·앱 준비 완료 검증은 별개다.

---

## 3. 예약 실행 — Timer

**Timer → Service → Process**의 관계를 기억한다. Timer는 스케줄을 선언하고 연결된 Service를 활성화한다. Timer 자체가 작업 명령을 실행하는 Service를 대체하지는 않는다.

`.service` + `.timer` 파일 한 쌍. `.timer`가 일정에 맞춰 `.service`를 실행.

### 파일 구조

```ini
# /etc/systemd/system/backup.service
[Unit]
Description=Daily Backup

[Service]
Type=oneshot
ExecStart=/usr/local/bin/backup.sh
```

```ini
# /etc/systemd/system/backup.timer
[Unit]
Description=Run backup daily

[Timer]
# 매일 03:00 (cron: 0 3 * * *)
OnCalendar=*-*-* 03:00:00
# 0~10분 사이 지연
RandomizedDelaySec=10m
# 비활성 기간에 놓친 일정이 있으면 재활성화 시 한 번 보정
Persistent=true
# 생략하면 같은 이름의 .service 사용
Unit=backup.service

[Install]
WantedBy=timers.target
```

### 등록 / 관리

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now backup.timer       # 등록 + 즉시 활성

systemctl list-timers --all                    # 등록된 모든 타이머 + 다음 실행 시각
systemctl status backup.timer                  # 상태
journalctl -u backup.service                   # 실행 로그
```

### OnCalendar 표현 (cron 비교)

| cron | systemd OnCalendar |
|---|---|
| `0 3 * * *` | `*-*-* 03:00:00` |
| `*/15 * * * *` | `*:0/15` |
| `0 9 * * 1-5` | `Mon-Fri 09:00` |
| `0 0 1 * *` | `*-*-01 00:00:00` |

검증: `systemd-analyze calendar "Mon-Fri 09:00"` — 다음 실행 시각 계산.

### cron 대비 장점

- 로그가 `journalctl -u <name>`로 다른 systemd 유닛과 동일 위치
- `Persistent=true`는 timer 비활성 기간의 누락 실행을 재활성화 시 한 번 보정
- Unit 의존성은 `Requires=` 등으로 표현하며, 실행 순서는 `After=` 등으로 별도 지정
- `OnBootSec=`, `OnUnitActiveSec=` 같은 상대 시간 표현

---

## 4. 기록 관찰 — journalctl

`systemctl`이 Unit의 상태를 제어한다면 `journalctl`은 기록을 조회한다.

systemd 로그 조회 도구.

### 기본 조회

```bash
journalctl                       # 전체 로그
journalctl -n 20                 # 최근 20개
journalctl -x -e                 # 마지막 로그부터 상세히
journalctl --no-pager            # 페이저 없이 출력
```

### 실시간 로그

```bash
journalctl -f                    # tail -f 처럼
journalctl -f -u <service>       # 특정 서비스
```

### 필터링

```bash
# 특정 서비스
journalctl -u <service>

# 특정 PID
journalctl _PID=872

# 로그 우선순위 (emerg, alert, crit, err, warning, notice, info, debug)
journalctl -p err

# 날짜/시간
journalctl --since "2024-01-09"
journalctl --since "2024-01-09" --until "2024-01-11"
journalctl --since yesterday
journalctl --since "-2hour"
```

### 조합 예시

```bash
# 특정 서비스 + 최근 50개 + 오류만
journalctl -u my-service -n 50 -p err
```

## 5. 서비스 진단 순서

```text
Unit 존재·정의 (systemctl cat)
 → manager 최신 정의 (daemon-reload)
 → 현재 상태 (systemctl status / is-active)
 → 실행 로그 (journalctl -u)
 → 실행 계정·권한·경로
 → 의존성·순서 조건
```

공식 매뉴얼: `man systemd.service` · `man systemd.unit` · `man systemd.timer` · `man systemd.special`

사용자 서비스 구조·세션 관련 근거:
- [systemd.unit — Unit 파일 검색 경로](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html)
- [pam_systemd — 사용자 세션과 XDG_RUNTIME_DIR](https://www.freedesktop.org/software/systemd/man/latest/pam_systemd.html)
- [loginctl — enable-linger](https://www.freedesktop.org/software/systemd/man/latest/loginctl.html)
