---
title: "Graphify 치트시트 — 코드 관계 탐색과 그래프 갱신"
description: "Graphify로 호출 관계를 찾고, 코드 그래프를 로컬에서 생성·갱신하는 방법을 정리한다."
date: "2026-12-18 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["graphify", "code-navigation"]
permalink: "/reference/tools/graphify/"
render_with_liquid: false
---

Graphify는 함수의 호출자, 파일의 의존 관계처럼 **여러 파일을 가로지르는 연결**을 탐색하는 도구다. 사람은 터미널이나 브라우저에서, 에이전트는 같은 그래프를 질의해서 읽을 파일을 좁히는 데 쓴다. 코드 탐색만 할 때는 AI 모델이나 에이전트가 필요 없다.

```text
코드          ── 구문 분석(AST) ──┐
문서·이미지   ── 의미 분석(선택) ─┴─→ graph.json ─┬─→ CLI: 정의·호출 경로·관련 노드
                                                  └─→ 내보내기: HTML·위키 등
```

화살표는 데이터 흐름이다. `graph.json`은 생성 시점의 스냅샷이므로 파일을 수정해도 질의 결과가 저절로 바뀌지는 않는다.

## 설치와 첫 인덱싱

`uv`가 설치된 환경에서 다음 명령을 실행한다. 패키지 이름은 `graphifyy`, 실행 이름은 `graphify`다.

```sh
uv tool install graphifyy
graphify --version

# 탐색할 저장소 루트에서 실행
graphify extract . --code-only
graphify export html
```

코드 전용 추출은 로컬에서 실행되며 모델 API 키가 필요 없다. `graphify-out/graph.json`이 생기면 터미널에서 질의할 수 있고, HTML을 내보냈다면 `graphify-out/graph.html`을 브라우저로 열 수 있다. `GRAPH_REPORT.md`까지 필요하면 `graphify cluster-only . --no-label`로 클러스터링을 다시 실행해 보고서를 만든다. `--no-label`은 모델을 통한 그룹 이름 지정을 건너뛴다.

## 탐색: 이름을 알면 심볼, 모르면 질문

예시의 파일명과 심볼은 탐색할 저장소에 맞게 바꾼다.

| 찾는 것 | 명령 | 결과 |
|---|---|---|
| 정의 위치 | `graphify def submit_order` | 정의의 `파일:줄` |
| 호출하는 곳 / 호출하는 대상 | `graphify callers normalize_order` / `graphify callees submit_order` | 들어오는 / 나가는 호출 관계 |
| 두 함수 사이 호출 경로 | `graphify chain submit_order normalize_order` | 호출 경로의 각 단계 |
| 코드 흐름을 넓게 탐색 | `graphify query "order submission validation"` | 키워드와 관련된 노드·관계 |
| 노드 주변 / 그래프상 최단 경로 | `graphify explain "OrderService"` / `graphify path "OrderService" "OrderRepository"` | 이웃 관계 / 연결 경로 |
| 변경 영향 또는 순환 의존성 후보 | `graphify affected "OrderService"` / `graphify cycles` | 역방향 연결 / 파일 단위 import 순환 |

`chain`은 **호출** 경로, `path`는 그래프에 있는 **관계** 경로다. `query`는 저장된 그래프를 탐색하는 명령이지, 현재 코드 전체를 읽어서 답변하는 챗봇이 아니다. 정확한 문자열을 한 번 찾는다면 `rg`부터 쓰고, 그래프에서 찾은 경로는 원본 코드로 확인한다. 그래프에서 연결을 못 찾았다고 런타임에서도 연결이 없다고 단정하지 않는다.

## 갱신: 코드와 문서를 나눠서

| 상황 | 명령·조치 |
|---|---|
| 최근 코드 변경을 반영하고 싶다 | 셸에서 `graphify update .` — 모델 없이 코드 그래프 갱신 |
| 편집 중 코드 변경을 계속 반영하고 싶다 | 별도 터미널에서 `graphify watch .` — 실행 중에만 감시, `Ctrl+C`로 종료 |
| Git 작업을 계기로 갱신하고 싶다 | `graphify hook install` 후 `graphify hook status` 확인 — 기존 훅과 `git config --get core.hooksPath`부터 확인 |
| 문서·이미지의 의미 관계도 갱신하고 싶다 | 스킬이 설치된 **에이전트 대화창**에서 `/graphify --update` — 셸의 `graphify update .`와 다르다 |

그래프를 쓰지 않는 동안에는 주기적으로 갱신할 필요가 없다. `STALE` 알림은 관련 파일이 마지막 그래프 생성 이후 바뀌었을 수 있다는 경고다. `graphify-out/needs_update`가 생겼다면 `graphify check-update .`로 의미 분석이 필요한지 확인한다.

의미 분석에서 `INFERRED`는 추론된 관계이지 소스에서 직접 확인한 관계가 아니다. 비공개 자료는 의미 분석을 맡길 모델에 입력이 전송될 수 있으므로 먼저 정책을 확인한다. 코드 전용으로 실행해도 그래프에는 파일 경로와 심볼이 남을 수 있으니 `graphify-out/`을 커밋하거나 공유하기 전에 확인한다.

## 생태계 (Ecosystem)

| 유형 | 프로젝트 | 역할 |
|---|---|---|
| 에이전트 연동 | [Graphify 스킬·MCP](https://github.com/Graphify-Labs/graphify) | 에이전트에서 그래프를 구축하거나 질의한다. CLI 사용에는 필요 없다. |
| 내보내기 | [Graphify 내보내기](https://github.com/Graphify-Labs/graphify) | `graphify export`로 HTML 외에 Obsidian, 위키, GraphML, 그래프 DB용 형식 등을 만든다. |

CLI 예시는 Graphify `0.9.129` 기준이다. 전체 명령은 `graphify --help`, 다른 에이전트 보조 도구와의 역할 구분은 [코딩 에이전트 보조 도구](2026-12-18-coding-agent-tools-reference.md)를 참고한다.
