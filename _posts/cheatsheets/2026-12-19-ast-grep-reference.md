---
title: "ast-grep — 구문 트리 기반 코드 검색·규칙 적용·치환"
description: "구문 트리 기반 코드 검색·규칙 적용·치환"
date: "2026-12-19 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["ast-grep"]
permalink: "/reference/tools/ast-grep/"
render_with_liquid: false
---

ast-grep은 소스 코드를 AST(추상 구문 트리)로 분석한 뒤 구조에 맞는 패턴으로 검색하거나 변경하는 CLI다.

## 작동 모델

```text
소스 파일 → 언어 파서(Tree-sitter) → AST
                                     │
코드 형태의 Pattern / YAML Rule ───────┤ 구조 매칭·조건
                                     ▼
                        일치 위치 + 캡처된 Meta Variable
                              │
                        검색 결과 / 치환 후보
```

텍스트 기반 정규식과 달리 구문 구조를 기준으로 매칭하지만 타입 추론·호출 관계까지 모두 분석하는 의미 분석 도구는 아니다.

## 대표 명령

```sh
ast-grep run -l ts -p 'console.log($MSG)' src/
ast-grep run -l ts -p 'console.log($MSG)' -r 'logger.info($MSG)' src/
ast-grep scan
```

| 구성 | 역할 |
|---|---|
| `-l` | 언어 선택 |
| `-p` | 코드 패턴 |
| `$MSG` | 하나의 구문 노드 캡처 |
| `$$$ARGS` | 여러 노드 캡처 |
| `-r` | 치환 패턴 |
| `scan` | 구성에 등록된 규칙 적용 |

규칙은 YAML로 관리하여 패턴, 노드 종류, 포함 관계 등 조건을 조합할 수 있다. 치환 결과를 먼저 확인하고 범위를 제한한 뒤 적용하며, Git diff와 테스트를 검토한다. 설치 버전의 `ast-grep run --help`로 적용 옵션을 확인한다.

## 역할의 경계

| 도구 | 검색 기준 |
|---|---|
| [ripgrep](2026-12-18-rg-reference.md) | 텍스트·정규식 |
| ast-grep | 구문 구조와 코드 패턴 |
| LSP | 언어 서버가 제공하는 타입·심볼·참조 |
| [Graphify](2026-12-18-graphify-reference.md) | 추출·구성한 코드 관계 그래프 |

실제로 필요한 검색 깊이를 기준으로 도구를 선택한다.

## 공식 문서

- [ast-grep Quick Start](https://ast-grep.github.io/guide/quick-start)
- [ast-grep 공식 문서](https://ast-grep.github.io/)
