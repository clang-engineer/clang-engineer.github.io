---
title: "코딩 에이전트 보조 도구 — 언제, 어떻게 쓰나"
description: "Context7·Graphify·RTK·Ponytail을 언제 쓰고 어떻게 호출하는지 정리한다."
date: "2026-12-18 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["coding-agent-tools"]
permalink: "/reference/tools/coding-agent-tools/"
render_with_liquid: false
---

> OMP 세션에서 쓰는 Context7·Graphify·RTK·Ponytail 빠른 사용법. 셸 명령과 에이전트 대화창에 입력하는 명령은 서로 다르다. 아래 예시는 각 도구가 설치된 환경을 전제로 한다.

| 도구 | 할 일 | 입력 위치 |
|---|---|---|
| Context7 | 라이브러리·프레임워크의 현재 문서 조회 | 에이전트 대화창 |
| Graphify | 저장소의 코드·문서 관계 탐색 | 에이전트 대화창 또는 셸 |
| RTK | 셸 명령 출력을 압축해 에이전트의 문맥 소비 절감 | 셸·에이전트의 명령 실행 |
| Ponytail | 작은 변경·검증 중심 작업 규칙과 코드 리뷰 | 에이전트 대화창 |

## Context7 — 문서가 필요한 질문

에이전트에 `React 19의 useEffect 정리 동작을 Context7 공식 문서로 확인해줘`처럼 요청한다. 설치된 Pi/OMP 확장은 `context7-docs` 스킬과 `resolve-library-id` → `query-docs` 도구를 제공한다. 라이브러리 이름으로 ID를 찾고, 선택한 ID로 한 주제씩 문서를 조회한다. 특정 라이브러리 버전이 중요하면 질문에 버전을 적는다. `CONTEXT7_API_KEY`는 선택 사항이며 한도 확대에 쓰인다. 비밀 키나 사내 코드를 문서 검색 질문에 넣지 않는다. 확장을 쓰는 환경이라면 동일한 Context7 MCP를 또 등록하지 않는다.

## Graphify — 코드 관계를 따라갈 때

에이전트에는 `이 저장소에서 인증 흐름을 /skill:graphify로 찾아줘`처럼 요청한다. 이미 `graphify-out/graph.json`이 있다면 재구축 대신 기존 그래프를 질의한다.

```sh
graphify query "인증 흐름은 어떤 파일을 거치나?"  # 넓은 관계 탐색
graphify callers validateToken               # 함수 호출자 탐색
graphify explain "AuthModule"                 # 개념·이웃 설명
```

그래프가 없는 작은 저장소에서 한 함수만 찾는다면 먼저 일반 파일 검색·LSP를 쓴다. 전체 그래프 생성은 파일 수와 문서량에 따라 시간·모델 사용량이 늘 수 있다. **비공개 저장소**에서는 전체 스킬 실행 대신 로컬 코드만 추출하는 `graphify extract . --code-only`와 `graphify cluster-only . --no-label`을 검토한다. 문서·이미지 의미 분석은 구성된 모델로 내용을 보낼 수 있고 `graphify-out/`에는 소스 정보가 남을 수 있으므로 저장·공유 정책을 먼저 확인한다.

## RTK — 압축된 명령 출력

OMP에 RTK 확장이 등록되어 있다면 에이전트의 `bash` 명령 출력을 필터링한다. 셸에서 직접 사용할 때는 다음처럼 실행한다.

```sh
rtk git status            # 짧은 Git 상태
rtk test npm test         # 실패 중심 테스트 출력
rtk bypass npm test       # 필터 없이 전체 출력 확인
rtk gain                  # 기록된 절감량 확인
```

RTK는 에이전트의 전용 `read`·`grep`·`find` 도구를 압축하지 않는다. 테스트 실패의 전후 문맥이나 진단 메시지가 필요하면 `rtk bypass <명령>`으로 원본을 확인한다. 출력 압축은 실제 명령의 성공·실패를 대신 판단하지 않는다.

## Ponytail — 작업 규칙 선택

아래는 **에이전트 대화창**에 입력하는 지시다. 셸 명령이 아니다.

```text
/ponytail lite     # 가벼운 최소 변경 규칙
/ponytail full     # 기본: 최소 변경 + 필요한 검증
/ponytail ultra    # 가장 강한 최소화
stop ponytail      # Ponytail 규칙 끄기
normal mode        # 위와 동일
```

현재 적용된 수준은 에이전트에 물어 확인할 수 있다. `full`은 변경 범위의 호출자·테스트까지 챙기되 요청하지 않은 옵션이나 추상화를 늘리지 않는다. 품질 검토가 필요하면 `ponytail-review`, 저장소 전체 감사는 `ponytail-audit`을 요청한다. 한 세션의 지시가 다음 세션의 기본 설정까지 영구 변경한다고 가정하지 않는다.

## 함께 쓸 때

라이브러리 동작을 모르면 **Context7**에서 문서를 확인하고, 여러 파일의 연결이 문제라면 **Graphify**로 탐색한다. 구현은 **Ponytail** 규칙으로 범위를 작게 유지하고, 명령 출력이 너무 길 때만 **RTK**로 줄인다. 압축 때문에 실패 원인이 가려지면 원본 출력으로 돌아간다.

관련 자료: [OMP 기본 명령](2026-12-18-omp-reference.md) · [Context7 Pi 확장](https://github.com/upstash/context7/tree/master/packages/pi) · [Graphify](https://github.com/Graphify-Labs/graphify) · [RTK](https://github.com/rtk-ai/rtk) · [Ponytail 설치](https://github.com/DietrichGebert/ponytail/blob/main/INSTALL.md#oh-my-pi-omp)
