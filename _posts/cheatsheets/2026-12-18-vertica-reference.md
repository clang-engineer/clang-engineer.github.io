---
title: "Vertica — SQL 세션·스키마·권한·작업 테이블"
description: "SQL 세션·스키마·유효 권한과 작업용/임시 테이블의 수명, 분석·적재·오류 진단을 정리한다."
date: "2026-12-18 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["vertica"]
permalink: "/reference/tools/vertica/"
render_with_liquid: false
---

> Vertica는 대규모 집계·분석을 위한 분산 컬럼형 SQL 데이터베이스다. `vsql`은 공식 CLI, JDBC·ODBC는 앱/SQL 도구의 연결 경로다. PostgreSQL과 닮은 문법이 있어도 함수·시스템 카탈로그·트랜잭션 동작이 모두 호환되지는 않는다.

## 작동 모델

```text
vsql / JDBC / ODBC 클라이언트
       │ 접속·인증
       ▼
DB 세션 [사용자 + 활성 역할 + search_path + 트랜잭션]
       │ SQL: 이름 해석 → 유효 권한 검사 → 실행
       ▼
스키마.테이블 / 뷰 ── 읽기·쓰기 ──> 분산 실행·컬럼 저장
       │                              │
       │ 정의·권한 확인               │ 실행 상태 확인
       ▼                              ▼
v_catalog                         v_monitor
```

테이블은 논리 객체이고, **Projection**은 정렬·분산·인코딩 등을 포함한 물리 저장 구조다. 세션은 특정 DB에 연결되며, 스키마는 그 안의 이름 공간이다. `search_path`는 스키마를 생략한 이름의 검색 순서를 바꾸지만 권한을 부여하지 않는다.

**30초 판단:** 접속 DB·사용자·활성 역할 확인 → 실패 SQL의 실제 대상 스키마 확인 → 스키마 권한과 테이블 권한을 나눠 확인. 스키마 목록이 보인다는 사실만으로 쓰기 권한을 판단하지 않는다.

## 1. 접속과 현재 세션

아래 호스트·DB·사용자와 `app_work`, `source_data`, `app_runner`, `events`는 예시다. 실제 접속 정보·비밀번호를 공개 문서나 셸 명령에 넣지 않는다. 클라이언트는 서버 버전에 맞는 공식 드라이버를 사용한다.

```bash
vsql -h db.example.com -p 5433 -d analytics -U app_runner -W
```

`-h` 호스트, `-p` 포트, `-d` DB, `-U` 사용자, `-W` 비밀번호 프롬프트. SQL 도구에서는 다음을 **각 문장별로 실행**한다.

```sql
SELECT VERSION();
SELECT CURRENT_DATABASE(), CURRENT_USER;
SHOW SEARCH_PATH;
SHOW ENABLED_ROLES;
SHOW AVAILABLE_ROLES;
```

- `ENABLED_ROLES`: 현재 세션에서 활성화된 역할. `AVAILABLE_ROLES`와 구분한다.
- SQL 도구에서 역할을 수동 활성화했다면 앱의 새 연결과 권한이 다를 수 있다. 역할 변경은 운영 정책 확인 후 수행한다.
- 세션 기본 경로를 바꾸는 `SET SEARCH_PATH TO app_work, public;`는 권한 오류의 우회책이 아니다. 앱 쿼리는 `app_work.events`처럼 대상 스키마를 명시하면 이름 해석을 추적하기 쉽다.
- JDBC URL 예: `jdbc:vertica://db.example.com:5433/analytics`. DB 이름과 스키마 이름은 다르다. PostgreSQL용 URL 옵션을 그대로 옮기지 않는다.

### 세 종류의 명령 구분

| 종류 | 형태 | 실행 위치 |
|---|---|---|
| 일반 SQL | `SELECT ... FROM v_catalog.tables;` | vsql·JDBC·ODBC |
| Vertica 메타 함수 | `SELECT GET_PRIVILEGES_DESCRIPTION(...);` | SQL로 호출하되 함수별 사용 제약 준수 |
| vsql 메타 명령 | `\dt`, `\d schema.table`, `\i file.sql`, `\q` | vsql 자체에서 해석; 일반 JDBC SQL 편집기에 보내지 않음 |

vsql에서 `\?`는 메타 명령 도움말, `\h`는 SQL 도움말이다. 파일 실행은 내용을 검토한 뒤 `vsql ... -f query.sql`, 단일 SQL 실행은 `vsql ... -c 'SELECT CURRENT_USER;'` 패턴을 쓴다. `...`는 실제 접속 옵션으로 대체한다.

## 2. 스키마·테이블·컬럼 탐색

`v_catalog`는 객체 정의를 조회하는 출발점이다. 시스템 테이블의 표시 범위는 접속 권한에 영향을 받는다.

```sql
SELECT schema_name
FROM v_catalog.schemata
WHERE is_system_schema = FALSE
ORDER BY schema_name;

SELECT table_schema, table_name, is_temp_table
FROM v_catalog.tables
WHERE table_schema IN ('app_work', 'source_data')
ORDER BY table_schema, table_name;

SELECT column_name, data_type, ordinal_position
FROM v_catalog.columns
WHERE table_schema = 'app_work'
  AND table_name = 'events'
ORDER BY ordinal_position;
```

일반 카탈로그 조회는 `IN`, `JOIN`, `UNION ALL` 등을 조합할 수 있다. 이 규칙을 관리용 메타 함수에 그대로 적용하지 않는다. 뷰 정의는 `v_catalog.views`, 물리 저장 구조는 `v_catalog.projections`에서 탐색한다.

## 3. 쓰기 권한 확인 — 스키마와 테이블을 분리

| 원하는 작업 | 우선 확인할 권한·조건 |
|---|---|
| 기존 객체 접근 | 대상 스키마 `USAGE` + 해당 객체의 작업 권한 |
| 새 일반 테이블 생성 | 대상 스키마의 `CREATE`·`USAGE` 확인 |
| 기존 테이블 조회 | 테이블 `SELECT` |
| 기존 테이블에 행 추가 | 테이블 `INSERT` |
| 기존 행 수정·삭제 | 테이블 `UPDATE`·`DELETE`; 쿼리가 읽는 객체의 권한도 확인 |
| 객체 변경·삭제 | 소유권 및 해당 DDL의 권한 조건; 데이터 `DELETE`와 `DROP TABLE`은 다름 |

### 현재 세션의 유효 권한

`GET_PRIVILEGES_DESCRIPTION`은 직접 부여·역할·상속을 반영한 권한 확인용 메타 함수다. DB 관리자 계정이 아니라 **문제가 발생한 앱 계정과 같은 역할 조건**으로 실행한다.

아래 세 문장은 **각각 독립 실행**한다. 두 스키마를 한 결과표로 만들려고 `UNION ALL`, `FROM`, 서브쿼리로 감싸지 않는다.

```sql
SELECT GET_PRIVILEGES_DESCRIPTION('SCHEMA', 'public');
```

```sql
SELECT GET_PRIVILEGES_DESCRIPTION('SCHEMA', 'app_work');
```

```sql
SELECT GET_PRIVILEGES_DESCRIPTION('TABLE', 'app_work.events');
```

`app_work.events`는 실제 존재하는 대상 테이블로 바꾼다. 여러 문장을 SQL 도구의 스크립트 실행으로 연속 실행할 수는 있지만, 결과 집합은 별도로 확인한다.

`v_catalog.grants`는 부여 내역을 조사할 때 사용한다. 사용자명으로 직접 부여 행만 필터링하면 역할·PUBLIC·소유권·상속을 놓칠 수 있으므로 그 결과만으로 유효 권한이 없다고 결론 내리지 않는다.

### 최소 권한 부여 패턴 — DBA/소유자 작업

아래는 **이미 승인·생성된 전용 작업 스키마**와 계정에 대한 예시다. 조회용 SQL이 아니라 실제 권한 변경이며, 부여 권한이 있는 관리자만 수행한다.

```sql
GRANT USAGE, CREATE ON SCHEMA app_work TO app_runner;
```

이 명령은 다른 소유자의 기존 테이블에 대한 읽기·쓰기를 자동 보장하지 않는다. 필요한 테이블만 별도 승인한다.

```sql
GRANT SELECT, INSERT, UPDATE, DELETE
ON TABLE app_work.events TO app_runner;
```

앱이 읽기만 하는 원천 데이터에는 쓰기 권한을 주지 않는다. `public`에 광범위한 권한을 열거나 `GRANT ALL`로 오류를 덮기보다, 실제 대상 스키마·작업·소유권을 먼저 확인한다. `TO app_runner`는 특정 사용자이고, `TO PUBLIC`은 모든 사용자에게 영향을 주는 대상이므로 혼동하지 않는다.

## 4. 작업용 테이블과 SQL 임시 테이블

이름에 `tmp_`가 붙었다고 SQL 임시 테이블은 아니다. **생성 구문과 물리 DB 세션의 수명**이 기준이다.

| 종류 | 정의 수명·공유 | 데이터 수명·공유 | 대표 용도 |
|---|---|---|---|
| 일반 테이블 | 명시적 삭제까지 유지; 권한에 따라 공유 | 트랜잭션 커밋 후 다른 세션에서도 사용 가능 | 여러 연결·비동기 작업 사이 결과 전달 |
| LOCAL TEMPORARY | 생성 세션에만 존재; 세션 종료 시 정의 삭제 | 현재 세션 전용; 커밋 정책에 따라 유지/삭제 | 같은 DB 연결 안의 중간 계산 |
| GLOBAL TEMPORARY | 명시적 삭제까지 정의 유지; 여러 세션에서 사용 가능 | 데이터는 각 세션 전용 | 정의 재사용; 세션 간 데이터 전달용은 아님 |

- LOCAL 임시 테이블은 `V_TEMP_SCHEMA`에 만들어진다. 별도 작업 스키마의 일반 테이블과 다르다.
- 임시 테이블의 기본 `ON COMMIT DELETE ROWS`는 커밋 시 행을 지운다. `ON COMMIT PRESERVE ROWS`도 **현재 세션 안에서만** 데이터를 유지한다.
- 연결 풀의 논리적 반환이 물리 세션 종료를 뜻하지 않을 수 있다. 반대로 다음 작업이 다른 연결을 받으면 이전 임시 데이터가 보이지 않는다.
- 여러 연결·노드의 작업이 결과를 공유해야 한다면 전용 스키마의 일반 작업 테이블과 실행 ID·정리 정책이 필요한지 검토한다. 권한 문제를 LOCAL TEMP로 바꾸는 것만으로 해결하려 하지 않는다.

### 같은 연결에서 확인하는 LOCAL TEMP 예시

**격리된 개발 세션에서만** 실행한다. 아래는 접속된 DB에 임시 객체를 만들고 삭제하는 예시이며, 운영 권한 진단을 위한 자동 실행 단계가 아니다. 기존에 같은 이름의 테이블이 없는지 확인하고, 생성이 실패하면 이후 문장을 실행하지 않는다.

```sql
CREATE LOCAL TEMPORARY TABLE tmp_demo_ids (id INT)
ON COMMIT PRESERVE ROWS;

INSERT INTO tmp_demo_ids VALUES (1);
COMMIT;
SELECT id FROM tmp_demo_ids ORDER BY id;
DROP TABLE tmp_demo_ids;
```

예상 결과는 같은 세션에서 `id = 1` 한 행이다. `PRESERVE ROWS`가 커밋 후에도 행을 유지하기 때문이다. 이 문서 작성 시 DB에 연결해 실행 검증한 결과는 아니다.

## 5. 분석·적재·운영 기능 지도

| 목적 | 기능·대표 문법 | 경계 |
|---|---|---|
| 집계·분석 | `SELECT`, `GROUP BY`, `WITH`, 윈도 함수 `... OVER (...)` | CTE가 항상 물리 테이블로 저장되는 것은 아님 |
| 대량 적재 | `COPY schema.table FROM ...` | 소스 경로·권한·거부 행·커밋 동작 확인; 일반 INSERT와 구분 |
| 변경 확정·취소 | `COMMIT`, `ROLLBACK` | 클라이언트 autocommit 확인; DDL을 rollback 가능한 테스트로 가정하지 않음 |
| 실행 계획 | `EXPLAIN SELECT ...` | 계획 조회와 실제 실행 성능 측정은 다름 |
| 실제 실행 분석 | `PROFILE SELECT ...` + 모니터링 | 실제 쿼리가 실행되므로 운영 부하 고려 |
| 최적화 통계 | `SELECT ANALYZE_STATISTICS('schema.table');` | 데이터 변경 뒤 계획 품질 관리; 부하·권한 확인 |
| 물리 설계 | Projection·정렬·분산, Database Designer | 인덱스만 추가하는 다른 DB의 처방을 그대로 적용하지 않음 |
| 실행 상태·자원 | `v_monitor.query_requests`, `v_monitor.sessions`, Resource Pool | 조회 권한·보존 기간·관리 명령의 영향 범위 확인 |
| 확장 분석 | Flex Tables·외부 테이블·UDx·VerticaPy | 반정형/외부 데이터와 확장 함수·ML 영역; 버전별 지원 확인 |
| 복구·배포 | 공식 백업/복구 도구, Enterprise/Eon 배포 문서 | 이 치트시트의 SQL 작업과 클러스터 관리 절차를 분리 |

Vertica의 DDL은 자동 커밋되며, `COPY`도 기본적으로 현재 트랜잭션을 커밋할 수 있다. 임시 테이블 등 예외와 `NO COMMIT` 옵션은 해당 버전의 [트랜잭션 문서](https://docs.vertica.com/23.4.x/en/admin/transactions/)를 확인한다. `BEGIN`으로 감싼 뒤 `ROLLBACK`하면 모든 실험이 사라진다고 가정하지 않는다.

## 6. 오류를 구분하는 순서

| 증상 | 먼저 확인 | 피할 조치 |
|---|---|---|
| `Permission denied for schema ...` | 실제 DB·계정·활성 역할, 실패 SQL 대상, 스키마 `USAGE`·`CREATE` | 앱 재시작만 반복, 무조건 public 전체 권한 부여 |
| 스키마는 보이는데 쓰기 실패 | 테이블 생성인지 기존 행 쓰기인지, 객체별 유효 권한 | 목록 표시를 쓰기 권한의 증거로 사용 |
| `Inappropriate usage of meta-function` | 메타 함수를 독립 `SELECT`로 실행했는지 | `UNION ALL`로 합치거나 서브쿼리에 삽입 |
| 임시 테이블/행이 사라짐 | LOCAL/GLOBAL, 물리 세션 변경, 커밋 정책·autocommit | GLOBAL이면 세션 간 데이터가 공유된다고 가정 |
| DB 도구에서는 성공, 앱에서 실패 | 실제 연결 DB·계정·역할·search_path·풀 세션 | 다른 계정의 성공을 앱 권한의 증거로 사용 |

JDBC 예외 이름이 `SQLSyntaxErrorException`이어도 실제 서버 메시지가 권한 거부라면 권한 경로를 진단한다. 수정 후에는 헬스 체크나 단순 `SELECT 1`이 아니라 **원래 실패한 작업**이 성공하는지 확인한다.

## 7. 생태계 (Ecosystem)

| 유형 | 프로젝트 | 역할 |
|---|---|---|
| 공식 CLI·드라이버 | [vsql·JDBC·ODBC](https://docs.vertica.com/24.2.x/en/connecting-to/) | 서버 연결·SQL 실행; 서버/클라이언트 호환성은 버전별 문서 확인 |
| Python 분석 | [VerticaPy](https://github.com/vertica/VerticaPy) | DB 내 분석·ML을 Python에서 조작 |
| SQL IDE | [Harlequin 치트시트](2026-12-18-harlequin-reference.md) | 편집·결과·카탈로그 UI; DB별 Adapter 필요 |
| Harlequin 확장 | [harlequin-odbc-vertica](https://github.com/clang-engineer/harlequin-odbc-vertica) | Vertica ODBC의 카탈로그 탐색을 보완하는 별도 어댑터 |
| 에디터 연동 | [dadbod-vertica.nvim](https://github.com/clang-engineer/dadbod-vertica.nvim) | vim-dadbod에 vsql 기반 Vertica 연결 추가 |

## 공식 문서·관련 글

- [GET_PRIVILEGES_DESCRIPTION](https://docs.vertica.com/23.3.x/en/sql-reference/functions/management-functions/privileges-and-access-functions/get-privileges-description) · [GRANT (schema)](https://docs.vertica.com/23.4.x/en/sql-reference/statements/grant-statements/grant-schema)
- [임시 테이블 수명과 커밋 정책](https://docs.vertica.com/25.1.x/en/admin/working-with-native-tables/creating-temporary-tables/) · [역할 활성화](https://docs.vertica.com/24.3.x/en/sql-reference/statements/set-statements/set-role/)
- [vsql 사용법](https://docs.vertica.com/24.2.x/en/connecting-to/using-vsql) · [테이블 카탈로그](https://docs.vertica.com/26.1.x/en/sql-reference/system-tables/v-catalog-schema/tables)
- [Harlequin용 Vertica ODBC 어댑터 구현·배포 기록](https://clang-engineer.github.io/posts/opensource/harlequin-odbc-vertica-adapter-pypi/) — 이 문서는 일반 SQL·권한 레퍼런스, 글은 어댑터 구현 경험을 다룬다.

**검증 범위:** 2026-11-30 작성. 공식 문서의 버전은 각 링크에 표시되어 있으며 실제 서버는 `SELECT VERSION()`으로 확인한다. SQL의 DB 실행 성공을 검증한 문서는 아니다. 공식 문서 사이트 이전으로 본문 열람이 제한되는 페이지가 있어, 검색 색인으로 확인한 항목도 포함한다. 버전별 세부 옵션은 설치된 서버의 문서를 우선한다.
