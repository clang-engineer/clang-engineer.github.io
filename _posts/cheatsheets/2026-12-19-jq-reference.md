---
title: "jq — JSON 입력을 필터로 조합하는 구조화 데이터 처리"
description: "JSON 입력을 필터로 조합하는 구조화 데이터 처리"
date: "2026-12-19 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["jq"]
permalink: "/reference/tools/jq/"
render_with_liquid: false
---

jq는 입력 JSON을 필터로 처리하여 JSON 값의 스트림을 생성한다. 입력 → 필터 → 출력 관계를 알면 반복문에 해당하는 작업도 필터로 조합할 수 있다.

## 작동 모델

```text
JSON 입력 → . (현재 값) → .items[] (여러 값으로 펼침)
                                  │
                                  ▼
                           select(조건)
                                  │
                                  ▼
                           .name (필드 추출)
                                  │
                     ┌────────────┴───────────┐
                     ▼                        ▼
                 여러 출력 값              [필터] 배열 수집
```

## 필터 문법

| 표현 | 역할 |
|---|---|
| `.` | 입력값 그대로 |
| `.name`, `.[0]` | 객체 필드·배열 인덱스 |
| `.[]` | 각 원소를 별도 결과로 |
| `select(.active)` | 조건을 만족하는 값만 전달 |
| `map(.name)` | 배열 원소별 변환 후 배열 |
| `{id, name}` | 필요한 필드로 새 객체 작성 |
| `sort_by(.name)`, `group_by(.type)` | 정렬·그룹화 |
| `//` | null 또는 false일 때 대안 |

```sh
jq '.items[] | select(.active) | .name' input.json
jq '[.items[] | {id, name}]' input.json
jq -r '.items[].name' input.json
jq --arg name 'Alice' '.items[] | select(.name == $name)' input.json
```

`-r`은 문자열을 JSON 따옴표 없이 출력한다. `--arg`는 문자열 값, `--argjson`은 JSON 값을 필터 변수에 전달한다. 셸 값은 필터 문자열에 직접 삽입하기보다 인자로 전달한다.

## 입력과 출력 제어

| 옵션 | 의미 |
|---|---|
| `-s` | 여러 입력 값을 배열 하나로 받음 |
| `-n` | 기본 입력 없이 필터 실행 |
| `-c` | 압축 JSON 한 줄 |
| `-e` | 마지막 결과가 false/null인지 등에 따라 종료 상태 설정 |
| `-f filter.jq` | 재사용할 필터 파일 |

```sh
curl -sS --fail https://example.com/api | jq '.items | length'
jq -n --arg name "$USER" '{name: $name}'
```

파이프라인에서 curl 실패와 jq 실패를 모두 검사하려면 셸의 파이프라인 종료 상태 처리도 확인한다. JSON 구조 변환은 jq, 텍스트 검색은 [ripgrep](2026-12-18-rg-reference.md), 대화형 구조화 셸 처리는 [Nushell](2026-12-18-nushell-reference.md)이 담당한다.

## 공식 문서

- [jq Manual](https://jqlang.org/manual/)
