---
title: "act — GitHub Actions 워크플로의 로컬 실행·검증"
description: "GitHub Actions 워크플로의 로컬 실행·검증"
date: "2026-12-19 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["act"]
permalink: "/reference/tools/act/"
render_with_liquid: false
---

act는 GitHub Actions 워크플로를 로컬에서 재현하는 도구다. CI/CD 서비스를 대체하기보다는 push하기 전에 작업을 검증하는 데 쓰인다.

## 작동 모델

```text
.github/workflows/*.yml + 이벤트
           │
           ▼
       act → Workflow / Job 선별
               │ runs-on에 따른 로컬 Runner 이미지
               ▼
           Docker 컨테이너 → Steps (run / uses)
                                   │
                                로그·결과
```

GitHub Actions의 핵심 계층은 이벤트 → Workflow → Job → Step이다. act는 로컬 체크아웃을 기반으로 해당 구조를 실행하지만 원격 서비스의 컨텍스트, 권한, Runner 환경을 모두 동일하게 구현하지는 않는다.

## 실행과 대상 지정

| 작업 | 명령 |
|---|---|
| 실행 가능한 Job 목록 | `act -l` |
| push 이벤트 실행 | `act push` |
| PR 이벤트 실행 | `act pull_request` |
| 특정 Job | `act -j test` |
| 특정 Workflow 파일 | `act -W .github/workflows/ci.yml` |
| 이벤트 JSON 제공 | `act pull_request -e event.json` |

처음에는 지원되는 Runner 이미지와 컨테이너 엔진이 필요하다. 저장소에서 실행하는 스크립트와 외부 Action을 읽고 신뢰할 수 있는 작업만 실행한다.

## 점검 순서

```text
YAML / Job 선택 확인 → 로컬 빌드·테스트 → 실제 GitHub Actions 실행
```

외부 배포, 클라우드 리소스 생성, 인증 토큰을 쓰는 작업은 테스트 환경을 분리한다. 로컬에서 통과했다고 원격 권한·네트워크·Runner 조건까지 검증된 것은 아니다. `gh run list` 등 GitHub 측 실행 상태는 [GitHub CLI](2026-12-18-gh-reference.md)를 이용한다. 컨테이너 실행 환경은 [Docker](2026-12-19-docker-reference.md)를 참고한다.

## 공식 문서

- [act 사용법](https://nektosact.com/usage/)
- [GitHub Actions](https://docs.github.com/en/actions)
