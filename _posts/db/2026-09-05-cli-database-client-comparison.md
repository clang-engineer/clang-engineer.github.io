---
title       : "CLI DB 클라이언트 비교 — 아키텍처와 선택 기준"
description : "Harlequin, SQLit, rainfrog, LazySQL, usql의 작업 방식과 연결 구조를 비교하고 Vertica 실사용 경험을 정리한다."
date        : 2026-09-05 21:20:00 +0900
updated     : 2026-11-29 17:45:00 +0900
categories  : [db, "Database Tools"]
tags        : [harlequin, sqlit, rainfrog, lazysql, usql, vertica, tui]
permalink   : /posts/cli-database-client-comparison/
redirect_from:
  - /posts/opensource/harlequin-vertica-tui-db-client/
pin         : false
hidden      : false
---

터미널 DB 클라이언트는 SQL 실행 인터페이스와 DB 연결 계층을 제공한다. 도구를 선택할 때는 지원 DBMS뿐 아니라 메타데이터 탐색, 결과 처리, 확장 방식도 확인해야 한다.

## 전체 구조

```text
사용자
 ├─ SQL REPL (usql)
 │    └─ 명령 입력 / 결과 출력 / 스크립트
 └─ TUI (Harlequin, SQLit, rainfrog, LazySQL)
      ├─ SQL Editor
      ├─ Data Catalog
      └─ Results Viewer / 선택적 Data Editor
                 │ 호출
                 ▼
          Adapter / Driver
                 │ DB Protocol
                 ▼
                DBMS
```

CLI와 TUI는 상호 배타적이지 않다. 하나의 도구가 비대화형 실행과 대화형 화면을 모두 제공할 수 있다.

## 주요 도구 비교

| 도구 | 언어 | 중심 작업 |
|---|---|---|
| [Harlequin](https://github.com/tconbeer/harlequin) | Python | SQL IDE와 어댑터 확장 |
| [SQLit](https://github.com/Maxteabag/sqlit) | Python | 연결 관리, SQL 실행, 결과 검색 |
| [rainfrog](https://github.com/achristmascarl/rainfrog) | Rust | 키보드 중심 탐색과 SQL 작성 |
| [LazySQL](https://github.com/jorgerojas26/lazysql) | Go | 연결 관리, 테이블 탐색, SQL 작성 |
| [usql](https://github.com/xo/usql) | Go | psql 스타일 범용 REPL |

SQLit은 Docker 탐색과 OS Keyring 연동, 드라이버 설치 안내를 제공한다. rainfrog는 DB별 지원 수준을 구분하며 PostgreSQL, MySQL, SQLite 외에도 DuckDB, Redshift, Oracle을 명시한다. LazySQL은 여러 연결과 탭을 지원한다. usql은 스크립트와 명령 중심 작업에 적합하다. 인기도는 [Radar](https://clang-engineer.github.io/radar/)의 CLI Database Clients 분야에서 확인한다.

## UI 프레임워크와 테마

Harlequin과 SQLit은 Textual을 사용한다. 같은 프레임워크를 사용하더라도 애플리케이션이 외부 테마 로딩을 제공하는지는 별개의 문제다. Harlequin은 내장 테마 이름을 선택할 수 있지만 외부 RGB 테마 파일 로딩은 확인되지 않았다. [이슈 #788](https://github.com/tconbeer/harlequin/issues/788)에서는 사용자 정의 테마와 SQL 구문 강조의 구현 비용을 논의했다. 같은 Textual 기반 HTTP 클라이언트 [Posting](https://posting.sh/guide/themes/)은 외부 YAML 테마를 지원한다.

Tinty를 연동할 때는 내장 테마 이름을 선택하는 방식과 실제 RGB 값을 공급하는 방식을 구분한다. 자세한 구조는 [TUI 프레임워크 비교](../terminal/2026-09-05-modern-tui-frameworks-abstraction.md)와 [Tinted Theming](../theme/2026-11-28-tinted-theming-architecture.md)을 참조한다.

## Vertica 실사용 사례

[Harlequin](https://harlequin.sh)에 Vertica를 연결하고 Data Catalog까지 정상화한 뒤 실제로 사용하다 보니 두 가지가 궁금해졌다.

- Harlequin은 조회 전용인가?
- DBeaver나 DataGrip처럼 테이블의 셀을 직접 수정할 수 있는가?

결론부터 말하면 **Harlequin은 조회 전용이 아니다.** 접속한 DB 계정에 권한이 있다면 `INSERT`, `UPDATE`, `DELETE`, DDL도 실행할 수 있다. 다만 Results Viewer에서 셀을 직접 수정하고 저장하는 **Data Editor 방식은 지원하지 않는다.**

그리고 Vertica까지 조건에 넣으면 TUI DB 클라이언트의 선택지는 더 좁아진다.

## Harlequin은 조회 전용이 아니다

Harlequin은 SQL IDE이므로 변경 가능 여부는 Harlequin이 아니라 접속 계정의 권한으로 결정된다.

```sql
SELECT * FROM patient;

UPDATE patient
SET status = 'ACTIVE'
WHERE patient_id = 100;
```

권한이 있다면 DML과 DDL을 실행할 수 있다. 운영 DB를 조회하는 용도라면 오히려 Read Only 계정을 별도로 사용하는 편이 안전하다.

## Results Viewer는 Data Editor가 아니다

DBeaver나 DataGrip에서는 테이블을 열고 셀 값을 수정한 뒤 저장할 수 있다. 클라이언트가 PK 등을 이용해 적절한 `UPDATE`를 만들어 주는 방식이다.

```text
┌────┬──────────┬─────────┐
│ ID │ NAME     │ STATUS  │
├────┼──────────┼─────────┤
│ 1  │ Alice    │ ACTIVE  │
│ 2  │ Bob      │ ACTIVE  │
│ 3  │ Charlie  │ BLOCKED │
└────┴──────────┴─────────┘
```

Harlequin의 Results Viewer는 이런 Data Editor가 아니다. 결과를 탐색하고 복사하거나 내보내는 데는 편리하지만 값을 변경하려면 SQL을 직접 작성해야 한다.

```sql
UPDATE users
SET status = 'ACTIVE'
WHERE id = 3;
```

현재 사용하면서 가장 아쉬운 부분이다.

## 다른 TUI DB 클라이언트는 어떨까?

### Harlequin

Harlequin은 SQL Editor와 Results Viewer뿐 아니라 Data Catalog를 제공한다.

```text
Database
└── Schema
    ├── Table
    │   ├── Column
    │   └── Column
    └── View
```

어댑터 구조를 가지고 있어 DBMS별 확장도 가능하다. Vertica의 경우 범용 ODBC 어댑터에서 발생한 Data Catalog 문제를 별도 어댑터로 보완했다.

다만 앞서 본 것처럼 inline cell editing은 없다.

### Rainfrog

[Rainfrog](https://github.com/achristmascarl/rainfrog)는 Rust로 작성된 터미널 DB 클라이언트다. Vim 스타일 조작과 깔끔한 TUI가 매력적이지만 PostgreSQL을 가장 높은 지원 등급으로 분류하며 MySQL, SQLite 등도 지원한다. 공식 지원 목록에는 Vertica가 없다.

Vertica가 필수인 환경에서는 이 차이가 크다.

### LazySQL 계열

lazygit과 비슷한 사용 경험을 지향하는 DB TUI 프로젝트들도 있다. 하지만 이쪽 역시 PostgreSQL, MySQL, SQLite처럼 대중적인 DBMS를 중심으로 지원하는 경우가 많다.

결국 **TUI + Vertica**라는 조건을 넣는 순간 선택지가 크게 줄어든다.

## 결국 문제는 Vertica 지원이다

PostgreSQL을 사용한다면 여러 TUI를 비교할 수 있다.

```text
PostgreSQL
   │
   ├── Harlequin
   ├── Rainfrog
   ├── LazySQL 계열
   └── 기타 TUI
```

하지만 내가 필요한 조건은 조금 다르다.

```text
Terminal UI
    +
SQL Editor
    +
Data Catalog
    +
Vim-friendly
    +
Vertica
```

이 조건에서는 현재 Harlequin이 가장 현실적인 선택이다.

범용 ODBC로 Vertica 쿼리 실행 자체는 가능했고, Data Catalog에서 발생한 호환성 문제는 [`harlequin-odbc-vertica`](https://github.com/clang-engineer/harlequin-odbc-vertica) 어댑터를 만들어 해결했다.

## 행 편집은 SQL로 대신한다

현재 사용 방식은 단순하다.

조회와 탐색은 Harlequin에서 한다.

```sql
SELECT *
FROM patient
WHERE patient_id = 100;
```

수정이 필요하면 SQL을 직접 작성한다.

```sql
UPDATE patient
SET status = 'ACTIVE'
WHERE patient_id = 100;
```

GUI의 Data Editor만큼 편리하지는 않지만 변경 대상과 조건이 SQL에 그대로 남는 장점도 있다. 특히 운영 데이터에서는 `UPDATE`와 `DELETE`의 `WHERE` 조건을 직접 확인한 뒤 실행하는 방식이 오히려 명확하다.

## 선택 기준과 실사용 결론

스크립트와 범용 REPL이 중요하면 usql, 빠른 연결과 SQL 실행이 중심이면 SQLit, 경량 탐색이 중요하면 rainfrog나 LazySQL, 특수 DBMS 확장이 필요하면 Harlequin을 우선 검토할 수 있다. 실제 도입 전에는 대상 DB의 연결, Catalog, 데이터 변경 및 트랜잭션 동작을 확인해야 한다.

Harlequin이 모든 면에서 DBeaver나 DataGrip을 대체하는 것은 아니다. 특히 **테이블 셀을 직접 수정하는 Data Editor 기능은 분명히 아쉽다.**

하지만 내 우선순위는 다음과 같다.

1. 터미널에서 사용할 수 있을 것
2. SQL 작성 경험이 좋을 것
3. Data Catalog가 있을 것
4. Vim 스타일로 조작할 수 있을 것
5. Vertica를 사용할 수 있을 것

이 조건에서는 현재 Harlequin이 가장 잘 맞는다.

```text
Harlequin
    │
    ├── SQL Editor
    ├── Results Viewer
    ├── Data Catalog
    │
    └── harlequin-odbc-vertica
             │
             └── Vertica
```

행 편집 기능 하나 때문에 GUI DB 클라이언트로 돌아가기보다는 당분간 **Harlequin + 직접 SQL 작성** 방식으로 사용하는 것이 내 환경에는 더 잘 맞아 보인다.

## 관련 글

- [Harlequin용 Vertica ODBC 어댑터를 만들어 PyPI에 배포하기](../reference/open-source/2026-08-31-harlequin-vertica-odbc-adapter.md) - 범용 ODBC에서 발생한 Vertica Data Catalog 문제와 전용 어댑터 구현 과정
- [Harlequin Cheatsheet](https://github.com/clang-engineer/devkit/blob/main/reference/cheatsheets/harlequin.md) - profile·keymap·기본 사용법
