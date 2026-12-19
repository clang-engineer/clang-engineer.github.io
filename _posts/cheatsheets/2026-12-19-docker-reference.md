---
title: "Docker — 이미지·컨테이너·볼륨과 Compose 상태 관리"
description: "이미지·컨테이너·볼륨과 Compose 상태 관리"
date: "2026-12-19 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["docker"]
permalink: "/reference/tools/docker/"
render_with_liquid: false
---

Docker CLI는 Docker Engine에 이미지와 컨테이너를 관리하도록 요청한다. Compose는 여러 서비스를 선언하고 같은 프로젝트 단위에서 실행·관리한다.

## 작동 모델

```text
Dockerfile / Build Context → docker build → Image
                                              │ run / create
                                              ▼
                                      Container (실행 상태)
                                       ├─ 쓰기 가능 레이어
                                       ├─ Volume / Bind mount
                                       └─ Network / Port publish

compose.yaml → Compose 프로젝트 → Engine의 여러 Service Container 관리
```

Image는 실행 템플릿, Container는 실행 인스턴스다. 컨테이너의 쓰기 레이어와 별도 볼륨은 수명이 다르다.

## 명령을 읽는 법

| 대상 | 대표 명령 |
|---|---|
| 이미지 생성·획득 | `docker build -t demo .`, `docker pull nginx` |
| 실행·조회 | `docker run --name web -d -p 127.0.0.1:8080:80 nginx`, `docker ps -a` |
| 실행 상태·로그 | `docker inspect web`, `docker logs -f web` |
| 실행 중인 환경 진입 | `docker exec -it web sh` |
| 중지·삭제 | `docker stop web`, `docker rm web` |
| 저장·연결 | `docker volume ls`, `docker network ls` |

`run`은 새 컨테이너 생성과 시작이고 `start`는 기존 컨테이너 시작이다. `exec`는 이미 실행 중인 컨테이너 안에서 새 프로세스를 실행한다.

## Compose — 여러 서비스를 선언

```yaml
services:
  web:
    image: nginx
    ports:
      - "127.0.0.1:8080:80"
    volumes:
      - content:/usr/share/nginx/html
volumes:
  content:
```

| 작업 | 명령 |
|---|---|
| 해석된 설정 확인 | `docker compose config` |
| 생성·갱신·실행 | `docker compose up -d` |
| 상태, 로그 | `docker compose ps`, `docker compose logs -f web` |
| 실행 중 명령 | `docker compose exec web sh` |
| 일시 중지·재시작 | `docker compose stop`, `docker compose start` |
| 프로젝트 컨테이너·네트워크 제거 | `docker compose down` |

`down -v`는 볼륨까지 삭제할 수 있으므로 DB 데이터가 있는 환경에서는 특히 주의한다. `docker system prune`도 삭제 대상 검토 없이 일괄 실행하지 않는다.

## 경계와 생태계

| 유형 | 도구 | 역할 |
|---|---|---|
| Engine 대안 | [Podman](https://podman.io/) | 컨테이너 관리 엔진·CLI |
| Desktop 실행 환경 | [Docker Desktop](https://www.docker.com/products/docker-desktop/) | macOS·Windows 등의 로컬 Engine 환경 |
| TUI | [lazydocker](https://github.com/jesseduffield/lazydocker) | 실행 중인 컨테이너 상태·로그 탐색 |
| 이미지 분석 | [dive](https://github.com/wagoodman/dive) | 이미지 레이어와 크기 확인 |

Compose가 단일 프로젝트 서비스 구성을 맡는다면 Kubernetes는 클러스터의 선언 상태와 실제 상태를 조정한다. 두 도구를 단순한 명령어 대체 관계로 보지 않는다.

## 공식 문서

- [Docker CLI](https://docs.docker.com/reference/cli/docker/)
- [Docker Compose](https://docs.docker.com/compose/)
