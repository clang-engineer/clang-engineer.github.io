# Developer Tooling & Developer Experience

> 개발자를 위한 소프트웨어와 개발 환경을 설계·구현하는 전문 분야를 탐색하는 커리어 로드맵.
>
> 최초 정리: 2026-12-01. 공개 가능한 기술적 성장 방향만 기록한다.

## 1. 전문 분야

Developer Tooling은 CLI, TUI, SDK, 에디터, 빌드 도구처럼 개발 작업을 지원하는 소프트웨어를 만드는 영역이다. Developer Experience(DevEx)는 이러한 도구와 개발 환경을 실제 개발자의 작업 흐름에 연결하여 마찰을 줄이는 영역이다.

```text
Developer Tooling
  ├─ CLI / TUI
  ├─ Shell / Terminal / Editor
  ├─ SDK / Build tooling
  └─ Packaging / Remote environments
                 │
                 │ 개발 과정에 적용
                 ▼
Developer Experience / Productivity
  ├─ 환경 재현과 온보딩
  ├─ 개발 워크플로 자동화
  └─ 공통 플랫폼과 피드백 개선
```

관심 축은 Linux·Shell·터미널 생태계와 개발 환경 자동화를 기반으로, 도구의 구조를 이해하고 직접 구현하는 역량까지 확장하는 것이다.

## 2. 관련 직무

| 직무 | 주요 업무 | 탐색 방향 |
| --- | --- | --- |
| Developer Tooling Engineer | CLI, SDK, 개발 도구 구현·배포 | 도구 자체 개발 |
| Developer Experience Engineer | 개발 환경, 온보딩, 워크플로 개선 | 도구 통합과 사용자 경험 |
| Developer Productivity Engineer | 공통 프레임워크, 자동화, 빌드·테스트 개선 | 생산성 문제 해결 |
| Platform Engineer | 내부 개발 플랫폼, CI/CD, 셀프서비스 | 기존 백엔드 역량과 연결 |
| Systems Software Engineer | 프로세스, 런타임, 시스템 소프트웨어 | 시스템 구현 역량 심화 |
| Open Source Engineer | 공개 소프트웨어 개발·유지보수 | 외부 사용자 및 협업 |

국내에서는 Developer Productivity, DevEx, Platform, Build/Release Engineering 등의 키워드도 함께 탐색한다. 같은 직무명이라도 조직마다 업무가 다르므로 실제 담당 업무를 확인한다.

## 3. 기업과 기술 생태계 탐색

아래 목록은 채용 중인 기업의 목록이 아니라, 관련 제품·기술과 채용 정보를 지속적으로 살펴볼 대상이다.

| 기업·조직 | 관련 분야 | 채용 페이지 |
| --- | --- | --- |
| Canonical | Linux, Go, 컨테이너, 개발 환경 | [Careers](https://canonical.com/careers) |
| JetBrains | IDE, 언어 도구, 개발자 생산성 | [Careers](https://www.jetbrains.com/careers/) |
| Warp | 터미널, AI 개발 워크플로 | [공식 홈페이지](https://www.warp.dev/) |
| Zed Industries | Rust 기반 에디터, 협업 | [공식 홈페이지](https://zed.dev/) |
| GitHub | 개발자 플랫폼, CLI, 자동화 | [Careers](https://www.github.careers/) |
| Docker | 컨테이너, 개발 환경 | [Careers](https://www.docker.com/career-openings/) |
| HashiCorp | 인프라 자동화, CLI | [Careers](https://www.hashicorp.com/careers) |
| Grafana Labs | 관측성, 오픈소스 도구 | [Careers](https://grafana.com/about/careers/) |
| 토스 | 사내 플랫폼, 공통 개발 도구 | [채용](https://toss.im/career) |
| 당근 | 개발 플랫폼, 인프라, 생산성 | [채용](https://about.daangn.com/jobs/) |

실제 채용 상태, 근무 국가, 원격 근무 가능 여부와 요구 경력은 지원 시점에 공식 공고에서 확인한다.

## 4. 포트폴리오와 근거

| 프로젝트 | 설명할 역량 | 추가로 확보할 근거 |
| --- | --- | --- |
| [Devkit](https://github.com/clang-engineer/devkit) | 도구 분류, 데이터 모델, 기술 문서 | 스키마 검증, 사용 사례 |
| [ecosystem-rankings](https://github.com/clang-engineer/ecosystem-rankings) | 수집기와 Viewer 분리, 자동 수집 | 재사용 사례, 데이터 품질 테스트 |
| [dotfiles](https://github.com/clang-engineer/dotfiles) | 재현 가능한 개발 환경, 설정 자동화 | 신규 환경 설치 검증, 호환성 |
| [Blog](https://clang-engineer.github.io/) | 기술 구조 설명, 비교와 선택 근거 | 구현·실험을 바탕으로 한 글 |

xxh와 chezmoi의 연동, 테마 자동화 등은 도구 통합 사례로 기록한다. 직접 구현한 기능, 외부 도구를 조합한 부분, AI의 도움을 받은 부분을 구분하고 실제 설명·검증 가능한 기여를 중심으로 정리한다.

## 5. 역량 발전 방향

| 영역 | 학습·실행 과제 |
| --- | --- |
| Go | CLI 구조, 인터페이스, 오류 처리, 테스트, 릴리스 |
| Rust | 소유권, 오류 처리, CLI/TUI 및 시스템 프로그래밍 |
| Linux Internals | 프로세스, Signal, PTY, IPC, 파일 권한 |
| 패키징 | OS·CPU별 빌드, 의존성, 배포, 재현성 |
| Developer Experience | 온보딩 마찰, 설정 복잡성, 작업 시간 측정 |
| Open Source | 이슈 분석, 재현 테스트, PR, 문서 및 릴리스 유지보수 |

단기적으로는 기존 백엔드·자동화 경험과 연결되는 생산성 개선 도구를 구현한다. 중기적으로는 Go 또는 Rust 프로젝트 하나를 지속적으로 개발하며 사용자 피드백, 테스트, 릴리스 경험을 확보한다. 시스템 프로그래밍은 목표 도구의 실제 문제와 연결해 학습한다.

## 6. 채용 요구사항 기록 방법

공고를 발견할 때 직무 이름뿐 아니라 실제 업무와 요구 역량을 비교한다.

| 확인 항목 | 기록 기준 |
| --- | --- |
| 공고 | 기업·직무·공식 URL·확인 날짜 |
| 핵심 업무 | 어떤 개발자 문제를 해결하는가 |
| 요구 역량 | 언어·시스템·빌드·배포·협업 |
| 대응 근거 | 설명하거나 시연할 수 있는 공개 프로젝트 |
| 역량 차이 | 아직 검증하지 못한 기술과 경험 |

종료된 공고는 시장 요구사항을 이해하는 자료로만 남긴다. 개인정보나 비공개 지원 이력은 별도 개인 공간에서 관리한다.

## 7. 탐색과 성장의 연결

```text
Radar      → 기술 발견과 생태계 변화 관찰
Devkit     → 도구 관계와 사용법 정리
Blog       → 구조 이해, 비교, 적용 사례
Dotfiles   → 실제 환경에 적용하고 검증
Career     → 역량을 직무 요구와 연결
```

도구 수나 문서 수를 전문성의 지표로 삼지 않는다. 문제를 정의하고, 적절한 도구를 선택하며, 필요하면 직접 구현하고, 실제 사용자에게 전달할 수 있는지를 성장 기준으로 삼는다.
