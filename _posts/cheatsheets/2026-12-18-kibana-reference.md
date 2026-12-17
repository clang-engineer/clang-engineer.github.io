---
title: "Kibana — 데이터 탐색·시각화·운영 치트시트"
description: "Data View·Discover·Lens·Dashboard와 KQL"
date: "2026-12-18 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["kibana"]
permalink: "/reference/tools/kibana/"
render_with_liquid: false
---

> Kibana는 Elasticsearch에 저장된 데이터를 **찾고, 해석하고, 시각화하고, 공유하는 인터페이스**다. 데이터를 직접 저장하는 검색 엔진이 아니며, Discover·Lens·Dashboard·Dev Tools의 역할이 다르다.

## 전체 작동 모델 — 조회·분석·공유

```text
Elasticsearch Index / Data Stream (실제 데이터)
                    │
             Data View (조회 대상)
                    │
             Time Range / KQL / Filter
                    │
             Elasticsearch 검색
                    │
        ┌───────────┴───────────┐
        ▼                       ▼
     Discover                 Lens
     문서·필드 탐색           집계·시각화
        │                       │
        └───────────┬───────────┘
                    ▼
              Dashboard
           필터·차트·공유

별도 경로: Dev Tools Console → Elasticsearch REST API
구성 관리: Saved Objects / Spaces / Privileges
```

**Discover·Lens는 분석 경로이고 Dev Tools는 별도의 API 실행 경로**다. 세 기능이 모두 Dashboard의 하위 단계는 아니다. Data View는 데이터를 복사하지 않고, Dashboard도 원본 데이터를 별도로 저장하지 않는다.

## 1. 데이터 접근 — Data View·시간 범위·필터

먼저 Elasticsearch에 Index 또는 Data Stream이 있어야 한다. 그다음 Kibana에서 해당 데이터에 맞는 Data View(예: `logs-*`)를 구성한다. 시간 기반 로그라면 올바른 Timestamp 필드를 선택하고, 우측 상단 시간 범위를 확인한다.

| 대상 | 역할 | 흔한 문제 |
|---|---|---|
| Index / Data Stream | 실제 데이터 저장 | 문서 자체가 없음 |
| Data View | 대상 패턴과 필드 정의 | Index 패턴 불일치 |
| Time Range | 조회 시간 제한 | 데이터가 있어도 결과 0건 |
| Filter | 구조화된 조건 | 다른 필터와 결합되어 결과 제외 |
| KQL | Kibana의 검색 조건 | Query DSL과 문법 혼동 |

**예시:** Discover에서 `service.name: "api" and http.response.status_code >= 500`을 입력하면 API 서비스의 5xx 응답을 찾는다. 실제 필드 이름과 매핑은 데이터셋에 따라 다르며, 시간 범위도 맞아야 한다.

## 2. 탐색 — Discover와 KQL

```text
Data View + Time Range
          │
          ▼
KQL / Filter → Elasticsearch 조회
          │
          ▼
문서 목록·필드·히스토그램
          │
          └─ 관심 필드 확인 → Lens·Dashboard로 확장
```

| 목적 | 대표 KQL |
|---|---|
| 특정 서비스 | `service.name: "api"` |
| 오류 코드 범위 | `http.response.status_code >= 500` |
| 필드 존재 여부 | `user.id: *` |
| 두 조건 결합 | `service.name: "api" and event.dataset: "access"` |
| 제외 | `not log.level: "debug"` |

KQL은 **필터링 중심의 언어**이며, Elasticsearch Query DSL의 모든 기능을 표현하지는 않는다. 검색창의 언어 모드(KQL·Lucene 등)를 확인한다. 필드 타입(`keyword`·`text`·숫자·날짜)에 따라 매칭 결과가 달라진다.

## 3. 시각화 — Lens에서 Dashboard까지

Lens는 Elasticsearch의 집계 결과를 시각화한다. Discover에서 문서와 필드가 예상대로 보이는지 확인한 뒤 차트의 시간 간격·집계 대상·분할 필드를 결정한다.

**Lens는 필드를 차트로 집계하는 곳**, Dashboard는 여러 시각화와 필터를 한 화면에서 사용하는 곳이다.

**대표 작업 흐름:** Discover에서 오류 이벤트의 필드를 확인 → Lens에서 X축을 `@timestamp`, Y축을 문서 수로 설정 → `service.name`으로 분할 → Dashboard에 추가 → 시간 범위와 필터를 조정한다.

| 표현 | 질문 |
|---|---|
| 시간별 Line / Area | 언제 증가했나? |
| Bar / Breakdown | 어떤 서비스·상태 코드가 많은가? |
| Metric | 총 요청·오류 건수는? |
| Table | 상위 서비스·호스트는? |
| Pie / Donut | 작은 범주의 비율은? |
| Heatmap | 두 차원에서 분포는? |
| Maps | 위치 데이터의 공간 분포는? |

시각화는 집계 결과다. **Dashboard에서 보이는 값은 필터·시간 범위·집계 방식에 따라 달라진다.** 저장된 차트 자체가 원본 데이터를 복제하는 것은 아니다.

## 4. Dev Tools — Elasticsearch API와의 경계

```http
GET logs-*/_search
{
  "size": 0,
  "query": {
    "range": {
      "@timestamp": { "gte": "now-1h" }
    }
  },
  "aggs": {
    "by_service": {
      "terms": { "field": "service.name" }
    }
  }
}
```

Console에서는 HTTP 메서드·경로·JSON Body를 작성한다. 위 예시는 최근 한 시간의 데이터를 서비스별로 집계한다. `service.name`은 집계 가능한 필드여야 하며, 실제 환경에서는 `service.name.keyword` 같은 별도 필드를 사용해야 할 수도 있다.

**KQL과 Query DSL은 다르다.** KQL은 Kibana의 검색창 필터 언어이고, Query DSL은 Elasticsearch에 전달하는 JSON 검색 언어다. [Elasticsearch 치트시트](2026-12-18-elasticsearch-reference.md)에서 Query DSL과 Shard 실행을 다룬다.

## 5. Saved Objects·Space·권한·진단

| 구성 | 역할 |
|---|---|
| Saved Objects | Dashboard·Data View·Visualization 등 구성 관리 |
| Space | 콘텐츠·기능의 논리적 분리 |
| Role / Privilege | Elasticsearch 데이터·Kibana 기능 접근 권한 |
| Alerting | 조건에 따른 탐지·알림 (설치 기능·권한 의존) |

### Saved Objects — 환경 간 구성 이전

대시보드나 Data View의 설정은 Saved Objects로 관리한다. Stack Management → Saved Objects에서 NDJSON을 export/import한다. 원본 Elasticsearch 데이터나 계정이 함께 복사되는 것은 아니다. 내보낼 때 관련 객체를 포함하면 Data View·시각화 등 참조 객체도 함께 내보낼 수 있다.

```http
POST kbn:/api/saved_objects/_export
{
  "objects": [{"type": "dashboard", "id": "<dashboard-id>"}],
  "includeReferencesDeep": true
}
```

API 호출에는 인증과 필요한 권한이 필요하다. HTTP 클라이언트에서는 `kbn-xsrf: true` 헤더를 사용한다. 버전별 import/export 호환성은 [Saved Objects 공식 문서](https://www.elastic.co/docs/explore-analyze/find-and-organize/saved-objects)를 참고한다.

### Alerting — 탐지와 알림 전달

```text
Rule → 주기적으로 데이터 / 조건 평가
     → 조건 충족 → Action → Connector → Email / Slack / Webhook 등
```

| 구성 | 목적 |
|---|---|
| Index threshold | 집계 값이 임계값을 넘는지 검사 |
| Elasticsearch query | 검색 결과가 정의한 조건을 만족하는지 검사 |
| Connector | 외부 알림 시스템의 연결 설정 (여러 Rule에서 재사용) |

### 버전 경계

7.x의 Index Pattern은 8.x에서 Data View 명칭으로 변경되었다. 8.x의 신규 Elasticsearch 설치는 보안 자동 구성 조건에 해당하면 기본적으로 인증과 TLS를 설정하므로 업그레이드·클라이언트 연결 시 기존 보안 구성을 확인한다. 신규 시각화는 Lens를 우선하며 TSVB 같은 기존 편집기의 최신 지원 범위는 공식 문서에서 확인한다.

**데이터가 안 보일 때:** Elasticsearch에서 문서 존재 확인 → Data View 범위 확인 → 시간 필드·시간 범위 확인 → KQL·Filter 확인 → 사용자 권한 확인 순으로 좁힌다. Kibana 화면에 결과가 없다고 곧바로 Logstash 수집 실패로 단정하지 않는다.

**Elastic Stack 연결:** [Logstash](2026-12-18-logstash-reference.md)는 이벤트를 수집·변환해 Elasticsearch로 전달하고, [Elasticsearch](2026-12-18-elasticsearch-reference.md)는 저장·검색하며, Kibana는 그 데이터를 탐색·분석한다. 세 도구를 반드시 함께 설치해야 하는 것은 아니다.

공식 문서: [Kibana Guide](https://www.elastic.co/docs/explore-analyze) · [Discover](https://www.elastic.co/docs/explore-analyze/discover) · [KQL](https://www.elastic.co/docs/explore-analyze/query-filter/languages/kql)
