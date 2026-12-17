---
title: "Mole Cheatsheet"
description: "macOS 디스크 분석과 캐시·프로젝트 산출물 정리, 앱 제거 시 삭제 전 검토."
date: "2026-12-18 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["mole"]
permalink: "/reference/tools/mole/"
render_with_liquid: false
---

macOS용 디스크 분석·정리·앱 제거·시스템 유지보수 CLI. 명령은 `mole`이 아니라 `mo`; 설치는 `brew install mole`(macOS 12+). 분석과 삭제를 구분하고, 삭제 전 대상과 범위를 검토한다.

## 30초 요약

```sh
mo analyze                     # 머신 전체 디스크 사용량 탐색(TUI)
mo analyze --json ~/Downloads  # 지정 경로 분석 결과를 JSON으로 출력
mo clean --dry-run             # 캐시·로그·앱 잔여 데이터 정리 후보 미리보기
mo history                     # Mole 작업 기록 확인
```

```text
대상 선택 → 분석·미리보기(읽기 중심) → 삭제 대상 확인 → 수동 실행 → 기록 확인
                │                     │
        analyze / --dry-run       clean / purge / installer / uninstall
        용량·경로·예상 작업          파일·앱 상태 변경
```

`--dry-run`은 **삭제하지 않는 미리보기**이지, 이후 실제 삭제가 안전하다는 보증은 아니다. `mo`를 `sudo`로 실행하지 말고, 필요한 권한은 도구가 요청하게 둔다.

## 기능별 대상과 명령

| 목적 | 확인 | 실제 실행·주의 |
|---|---|---|
| 디스크 사용량 | `mo analyze [경로]`, `mo analyze --json [경로]` | 분석만 수행; 경로 생략 시 머신 전체 |
| 시스템 캐시·로그·앱 잔여물 | `mo clean --dry-run` | `mo clean` — 일부 항목 영구 삭제 |
| 설치된 앱과 부속 파일 | `mo uninstall --list`, `mo uninstall --dry-run 앱이름` | `mo uninstall 앱이름` — 기본적으로 휴지통; `--permanent`는 건너뜀 |
| 프로젝트 빌드 산출물 | `mo purge --help`(기본 경로), `mo purge --dry-run` | `mo purge` — 영구 삭제. 루트 설정은 `mo purge --paths` |
| 다운로드한 설치 파일 | `mo installer --dry-run` | `mo installer` — 영구 삭제 |
| 유지보수 작업 | `mo optimize --dry-run` | `mo optimize` — 서비스·캐시 상태 변경 |
| Universal 앱 크기 | `mo slim --dry-run` | `mo slim` — Intel 코드 제거, 원본 앱을 휴지통에 이동한 뒤 교체 |
| 현재 시스템 상태 | `mo status` | 실시간 상태 표시 |
| 작업 내역 | `mo history`, `mo history --json` | 정리·삭제 기록 조회 |

## 안전한 정리 순서

1. `mo analyze` 또는 `mo analyze --json <경로>`로 실제 큰 경로를 확인한다. 캐시 총량과 특정 앱의 데이터 용량은 같은 의미가 아니다.
2. `mo clean --dry-run`으로 후보를 검토한다. 전체 파일 목록이 필요하면 미리보기에서 출력한 경로를 확인한다. 프리뷰에 빠진 앱과 읽기 권한이 없는 경로는 정리 대상으로 추정하지 않는다.
3. 프로젝트 산출물은 `mo purge --help`에서 기본 **탐색 루트**를 확인한다. 필요하다면 `mo purge --paths`로 루트를 설정하고 `mo purge --dry-run`으로 후보를 검토한다. `--yes`는 무인 정리 옵션이므로 목록 검토 용도로 쓰지 않는다.
4. 지울 범위를 결정한 후에만 대응하는 명령을 수동 실행한다. 작업 후 `mo history`와 `mo analyze`로 결과를 확인한다.

`mo clean --whitelist`와 `mo optimize --whitelist`는 보호 대상을 관리한다. 제거할 수 없는 작업이나 권한·대상 범위가 불분명한 경우, 권한을 무작정 높이지 말고 도구가 보고한 제외 사유와 목록을 확인한다. Docker 데이터, 개발 환경의 캐시, 앱의 개인 데이터는 규모가 크더라도 무조건 삭제 가능한 쓰레기가 아니다.

## 생태계 (Ecosystem)

| 유형 | 프로젝트 | 역할 |
|---|---|---|
| 공식 앱 | [Mole for Mac / Windows](https://mole.fit/) | CLI와 별도인 네이티브 앱 |
| 공식 에이전트 스킬 | [Mole 저장소의 에이전트 스킬](https://github.com/tw93/Mole/tree/main/.agents/skills/mole) | 에이전트에 삭제 전 검토 절차를 제공하는 선택적 통합 |

[공식 README](https://github.com/tw93/Mole#readme)에서 플랫폼·옵션과 삭제 정책의 최신 내용을 확인한다.
