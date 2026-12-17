---
title: "systemd & journalctl Cheatsheet"
description: "서비스와 타이머 관리, journalctl 로그 확인."
date: "2026-12-18 00:00:00 +0900"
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

사용자 Unit은 일반적으로 `User=` 없이 manager 소유 사용자로 실행하며 `WantedBy=default.target`을 사용한다. `systemctl --user`는 사용자 D-Bus에 요청한다. 로그인 세션 없이 계정만 전환하면 `Failed to connect to bus`가 발생할 수 있다. 사용자 manager와 실제 bus 소켓이 있는지 확인하고 필요할 때 현재 사용자로 다음을 진단한다.

```sh
export XDG_RUNTIME_DIR=/run/user/$(id -u)
export DBUS_SESSION_BUS_ADDRESS=unix:path=$XDG_RUNTIME_DIR/bus
ls -l "$XDG_RUNTIME_DIR/bus"
systemctl --user status myapp.service
journalctl --user -u myapp.service -f
```

관리자 조회는 권한이 허용될 때 `journalctl _SYSTEMD_USER_UNIT=myapp.service`도 가능하다. 직접 로그인에서도 문제가 반복되면 PAM·세션·linger 구성을 확인한다.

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

```bash
sudo loginctl enable-linger {username}
loginctl show-user {username} -p Linger
```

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
