# Radar 분야 전수 점검 기록

- 기록 기준일: 2026-12-13, 한국 표준시(KST)
- 문서 유형: Record / Decision
- 대상: `ecosystems.yml`의 60개 분야와 해당 수집·분류 정책
- 상태: 분야 판단·설정 변경·재수집·배포 및 공개 화면 확인 완료

## 판단의 기준

Radar의 분야는 사용자가 도구를 선택하거나 새로운 프로젝트를 발견할 때 들어오는 탐색 경로다. 개인에게 모든 분야의 도구가 필수라는 뜻은 아니다. 사용 환경에 따라 필요 없는 분야가 있어도, 그 분야를 찾는 사용자의 선택 목적이 분명하면 수집 대상으로 유지할 수 있다.

현재 구성에는 기능별 분야, 특정 호스트의 확장 생태계, GitHub 전체를 살펴보는 관점이 함께 있다. 이들을 모두 같은 수준의 대체 도구 목록으로 취급하지 않는다. 같은 저장소가 둘 이상의 실제 역할을 제공하면 여러 분야에 포함할 수 있다. 반대로 이름·topic·설명에 관련 단어가 있다는 사실만으로 해당 역할을 제공한다고 판단하지 않는다.

아래의 **유지**는 현재의 선택·발견 목적을 보존한다는 판단이다. 모든 사용자에게 필수라는 평가나 영구적으로 바꾸지 않는다는 결정은 아니다. **경계 검토**는 현재 탐색 목적을 유지하면서 이름·포함 범위·인접 분야의 관계를 더 명확히 한다는 뜻이다. 분야 수를 줄이거나 늘리는 목표를 먼저 두지 않는다.

분야의 이름·ID와 현행 기준은 [설정 원본](../ecosystems.yml)을 따른다. 이번 판단을 재현할 고정 근거는 [최종 분류 설정 커밋](https://github.com/clang-engineer/clang-engineer.github.io/commit/b9499ba21977a950d9135697972b182397462f2e)과 [수집 보호·Herdr manifest 검증 구현 커밋](https://github.com/clang-engineer/ecosystem-rankings/commit/77700bcb2df983ad38f25da46561d4926c9d2a4b)이다.

## 60개 분야별 판단

판단 결과는 **56개 유지, 4개 경계 검토**다. 60개 분야를 유지하되, 경계 검토 4개는 Other Shell Plugins·Agent Tools·Agent Extensions·Search Engines다.

표는 점검 당시 설정 순서로 작성했다. 호스트별 확장은 호환성이 선택 조건이라는 이유로 유지하고, 기능별 분야는 해결하려는 작업과 산출물의 차이로 구분한다.

| 분야 | 선택·발견 목적 | 유지 또는 경계 검토 | 판단 근거 |
|---|---|---|---|
| Stars 상위 저장소 (`github-top-stars`) | 분야를 정하기 전에 GitHub의 넓은 관심 분포와 새로운 프로젝트를 탐색한다. | 유지 | 전체 탐색 관점의 진입점이다. 세부 분야와 저장소가 겹쳐도 같은 분류 목적의 반복으로 보지 않는다. |
| Terminal File Managers (`terminal-file-managers`) | 터미널에서 디렉터리를 탐색하고 파일을 관리할 도구를 고른다. | 유지 | 파일 이동·미리보기·조작이라는 작업이 분명하다. 검색 도구나 셸 자체와 선택 기준이 다르다. |
| Terminal Emulators (`terminal-emulators`) | 셸과 터미널 프로그램을 표시하고 입력을 전달할 실행 화면을 고른다. | 유지 | 렌더링·플랫폼 통합·입력 기능을 비교하는 분야다. 셸 언어와 세션 관리 도구를 대신하지 않는다. |
| Terminal Multiplexers (`terminal-multiplexers`) | 터미널 세션과 여러 작업 화면을 유지·전환할 도구를 찾는다. | 유지 | 세션 지속성과 작업 공간 관리가 독립적인 선택 문제다. 터미널 에뮬레이터와 함께 사용할 수 있다. |
| 코딩 폰트 (`coding-fonts`) | 코드를 읽을 때 필요한 글리프·가독성·문자 구분을 비교한다. | 유지 | 개인의 선택 사항이지만 폰트 탐색 목적은 분명하다. 색상 테마와 비교축이 다르다. |
| Developer Color Themes (`developer-color-themes`) | 편집기와 터미널에 적용할 색상·테마 자산을 찾는다. | 유지 | 색상 구성 자체를 선택하는 분야다. 테마를 생성하거나 적용하는 Theme Managers와 산출물이 다르다. |
| Shell Prompts (`shell-prompts`) | 셸 프롬프트에 작업 상태와 정보를 표시하는 방식을 고른다. | 유지 | 프롬프트의 정보량·표현·반응성을 비교할 수 있다. 셸 구현이나 일반 플러그인과 목적을 구분한다. |
| Window Managers (`window-managers`) | 데스크톱 창의 배치와 전환 방식을 선택한다. | 유지 | 운영체제의 창 관리 작업을 해결한다. 애플리케이션 실행이나 반복 작업 자동화와 목적이 다르다. |
| CLI Search & Interaction (`cli-search-tools`) | 명령행에서 파일·텍스트·선택 후보를 찾고 탐색한다. | 유지 | 탐색과 대화형 선택을 위한 실행 도구를 모은다. 특정 호스트의 검색 플러그인과 별도 진입점을 제공한다. |
| Neovim Ecosystem (`neovim-plugins`) | Neovim에 맞는 플러그인·배포 구성·연동 도구를 찾는다. | 유지 | 설치 호스트와 호환성이 사용자의 첫 조건이다. 일반 편집기나 다른 호스트의 확장과 합치지 않는다. |
| Tmux Ecosystem (`tmux-plugins`) | tmux의 상태 표시·세션·작업 흐름을 확장한다. | 유지 | tmux를 사용하는 사람이 찾는 생태계다. tmux 본체 선택과 확장 선택은 다른 질문이다. |
| Herdr Plugins (`herdr-plugins`) | Herdr용 manifest를 제공하는 기능 확장을 발견한다. | 유지 | manifest의 필수 정보와 실행 항목을 기준으로 구분한다. 독립 앱도 유효한 Herdr manifest를 제공하면 포함할 수 있다. |
| Yazi Ecosystem (`yazi-plugins`) | Yazi의 미리보기·파일 작업·외부 연동 기능을 확장한다. | 유지 | Yazi 사용자의 호환성 조건으로 묶는다. 파일 관리자 본체와 기능 확장의 선택을 구분한다. |
| fzf Ecosystem (`fzf-ecosystem`) | fzf를 셸·편집기·Git 작업에 연결하는 도구를 찾는다. | 유지 | fzf 자체를 고르는 목적과 fzf를 활용하는 연동을 찾는 목적이 다르다. 여러 호스트를 지원하는 연동도 유효하다. |
| Shells (`shell-environments`) | 명령 해석과 대화형 작업 환경이 되는 셸을 선택한다. | 유지 | 셸 언어와 실행 환경 자체를 비교한다. 프롬프트·자동완성·플러그인은 별도 선택 대상이다. |
| Zsh Plugins (`zsh-plugins`) | Zsh의 자동완성·입력·설정·플러그인 관리 기능을 찾는다. | 유지 | Zsh라는 호스트 조건이 명확하다. 비슷한 기능의 Fish 확장과 설치 호환성을 공유하지 않는다. |
| Fish Plugins (`fish-plugins`) | Fish의 입력·자동완성·작업 보조 기능을 찾는다. | 유지 | Fish 호환성이 선택의 핵심이다. 다른 셸 확장과 기능이 비슷하다는 이유로 합칠 필요는 없다. |
| Other Shell Plugins (`shell-plugins`) | Bash·Nushell 및 여러 셸에서 쓰는 확장을 발견한다. | 경계 검토 | 프레임워크·줄 편집기·자동완성·스크립트·패키지 관리가 섞여 있다. 내용은 유효하므로 Other Shell Plugins라는 이름과 포함 범위를 함께 검토한다. |
| Version Control Tools (`git-tui`) | 버전 관리 이력·변경·브랜치·리뷰 작업을 수행할 도구를 고른다. | 유지 | 현재 이름은 Version Control Tools다. Git 화면 도구뿐 아니라 Jujutsu와 diff 도구 등 실제 버전 관리 역할을 기준으로 본다. |
| Log Viewers & Analyzers (`log-viewers`) | 로그를 읽고 검색하며 패턴과 요청 흐름을 분석한다. | 유지 | 이미 생성된 로그를 탐색하는 작업이 중심이다. 자원 모니터나 통합 관측 플랫폼과 사용 범위가 다르다. |
| Terminal System Monitors (`terminal-system-monitors`) | 터미널에서 호스트의 프로세스와 자원 사용 상태를 관찰한다. | 유지 | 로컬·원격 호스트의 즉시 상태 확인이 목적이다. 장기 수집·집계 플랫폼과 별도 선택 가치가 있다. |
| Terminal Editors (`terminal-editors`) | 터미널 안에서 문서를 편집할 편집기를 고른다. | 유지 | 실행 환경과 편집 방식이 분명한 선택 조건이다. 언어 분석 서버나 편집기 확장과 구분한다. |
| CLI Database Clients (`cli-database-clients`) | 터미널에서 데이터베이스에 접속하고 쿼리·결과를 다룬다. | 유지 | 서버를 운영하는 목적과 기존 데이터베이스를 사용하는 목적이 다르다. 데이터베이스 엔진 분야와 함께 유지한다. |
| Mesh VPN & Overlay Networks (`mesh-vpn`) | 장치·네트워크 사이에 사설 연결과 오버레이 네트워크를 구성한다. | 유지 | 연결을 구성하는 목적이 있다. 원격 로그인·네트워크 진단과 다르며, 컨테이너 내부 네트워크만 제공하는 구현은 별도로 판단한다. |
| CLI HTTP & API Clients (`cli-http-api-clients`) | HTTP 요청과 API 호출을 만들고 응답을 확인한다. | 유지 | 서비스 인터페이스를 직접 시험·사용하는 작업을 해결한다. 브라우저 자동화나 네트워크 경로 진단과 구분된다. |
| Agent Runtimes (`ai-coding-agents`) | 코딩 작업을 계획하고 도구를 실행할 에이전트 런타임을 고른다. | 유지 | 작업을 수행하는 주체를 선택하는 분야다. 런타임에 연결하는 보조 도구·스킬·플러그인과 역할이 다르다. |
| Agent Skills (`agent-skills`) | 에이전트가 특정 작업에 적용할 재사용 가능한 절차와 스킬을 찾는다. | 유지 | 스킬이라는 배포·사용 단위가 선택에 유용하다. 같은 저장소가 실행 도구도 제공하면 두 역할을 함께 인정한다. |
| Agent Tools (`agent-tools`) | 에이전트가 사용하는 검색·코드 이해·컨텍스트·출력 압축 도구를 찾는다. | 경계 검토 | 작업 보조라는 목적은 유지한다. Extensions와의 정당한 중복을 허용하되, 일반 ML 모델이나 채팅 화면을 단어 일치만으로 포함하지 않는다. |
| MCP Servers (`mcp-servers`) | MCP를 통해 에이전트에 외부 도구와 데이터를 제공할 구현을 찾는다. | 유지 | MCP(Model Context Protocol)의 서버 제공 여부가 선택 조건이다. 해당 프로토콜의 클라이언트·표준·SDK라는 사실만으로 서버로 분류하지 않는다. |
| Agent Extensions (`agent-extensions`) | 에이전트에 훅·메모리·플러그인 등 추가 기능을 연결한다. | 경계 검토 | 연결 방식과 추가 기능을 찾는 목적은 유효하다. 메모리 도구와 Tools의 중복을 허용하고 표준 문서·교육 자료만 있는 저장소는 구분한다. |
| Agent Bundles (`agent-bundles`) | 여러 스킬·설정·작업 규약을 묶어 제공하는 구성을 찾는다. | 유지 | 여러 구성요소를 함께 도입하려는 선택 목적이 있다. 단일 도구와의 기능 중복만으로 같은 분야라고 보지 않는다. |
| Agent Orchestration (`agent-orchestration`) | 여러 에이전트의 역할·실행 순서·병렬 작업을 조정한다. | 유지 | 에이전트 간 협업을 구성하는 목적이다. 개별 런타임 선택이나 단일 보조 도구와 다른 판단 기준이 필요하다. |
| System Package Managers (`package-managers`) | 운영체제와 사용자 환경에 설치할 패키지를 관리한다. | 유지 | 설치·업데이트·의존성 관리라는 목적을 가진다. 프로젝트별 런타임 버전이나 환경 변수 관리와 구분한다. |
| Development Environment Managers (`development-environment-managers`) | 프로젝트별 런타임·도구 버전·환경을 준비하고 전환한다. | 유지 | 프로젝트 환경의 재현성과 전환을 해결한다. 시스템 패키지 설치와 닷파일 동기화만으로 대체되지 않는다. |
| Dotfiles Managers (`dotfiles-managers`) | 여러 장치의 개인 설정 파일을 관리하고 적용한다. | 유지 | 설정의 배포·템플릿·상태 관리가 목적이다. 개발 도구 설치나 비밀 정보 저장과 별개로 선택할 수 있다. |
| Data Processing (`cli-data-processing`) | JSON·YAML·CSV 등 구조화된 데이터를 조회·변환한다. | 유지 | 입력 데이터의 구조를 다루는 도구를 찾는 분야다. 데이터베이스 저장 엔진이나 일반 파일 탐색과 역할이 다르다. |
| File & Text Utilities (`cli-file-text-utilities`) | 파일 표시·목록·용량·문자열·압축 작업을 수행한다. | 유지 | 명령행 파일 작업의 기능별 대안을 발견할 수 있다. 구조화된 데이터 처리와 목적이 겹치는 도구는 실제 기능으로 판단한다. |
| Browser Automation (`browser-automation`) | 브라우저를 제어해 웹 상호작용을 자동화한다. | 유지 | 브라우저 상태와 페이지 상호작용을 다루는 목적이다. HTTP 호출 도구와 함께 사용할 수 있다. |
| Benchmarking (`cli-benchmarking`) | 명령 실행과 서비스 부하의 성능을 측정한다. | 유지 | 측정·비교를 위한 도구 선택이 독립적이다. 서로 다른 부하 유형의 결과를 직접 우열로 비교하지는 않는다. |
| Secret Management (`secret-management`) | 비밀 정보의 저장·암호화·배포·접근을 관리한다. | 유지 | 일반 설정 관리와 별도의 보안·운영 요구가 있다. 패키지나 닷파일 도구와 합칠 근거가 없다. |
| Task Runners (`task-runners`) | 반복 명령을 이름 있는 작업과 의존 관계로 실행한다. | 유지 | 개발 작업을 호출·조합하는 목적이다. 컴파일·번들링 산출물을 만드는 Build Tools와 구분한다. |
| Command Help (`cli-help`) | 명령의 사용법과 예시를 찾아 실행 방법을 익힌다. | 유지 | 아직 모르는 명령의 사용법을 찾는다. 자신이 과거에 실행한 명령을 복원하는 Command History와 별개다. |
| Container TUI (`container-tui`) | 터미널 화면에서 컨테이너·클러스터 상태를 보고 조작한다. | 유지 | 운영 인터페이스를 선택하는 목적이다. 컨테이너 실행 엔진이나 오케스트레이터 구현과 구분한다. |
| Command History (`command-history`) | 자신이 실행한 명령을 검색·복원·동기화한다. | 유지 | 개인 실행 이력을 재사용한다. 일반 명령 도움말과 입력 대상·사용 상황이 다르다. |
| Language Servers (`language-servers`) | 편집기에 언어 분석·진단·자동완성 기능을 제공한다. | 유지 | LSP(Language Server Protocol) 서버 구현을 찾는 목적이다. 클라이언트·설정·명세 문서와 구분한다. |
| Build Tools (`build-tools`) | 소스와 자산을 실행·배포 가능한 산출물로 만든다. | 유지 | 컴파일·번들링·의존성 처리의 선택 문제다. 일반 명령을 조합하는 Task Runners와 목적을 분리한다. |
| Code Quality (`code-quality`) | 정적 분석·린트·포맷으로 코드 문제와 일관성을 점검한다. | 유지 | 코드를 분석하거나 수정하는 품질 도구를 찾는다. 코드 편집 화면이나 성능 측정 도구와 구분한다. |
| Application Launchers (`desktop-launchers`) | 앱·명령·작업 진입점을 빠르게 찾아 실행한다. | 유지 | 작업 시작을 줄이는 도구 선택이 목적이다. 창 배치나 임의의 반복 작업 자동화와 별도 관점을 제공한다. |
| Desktop Automation (`desktop-automation`) | 데스크톱 입력과 여러 앱의 반복 작업을 자동화한다. | 유지 | 사용자가 정의한 동작을 실행하는 도구를 찾는다. 런처에 실제 자동화 기능도 있으면 중복 역할을 인정한다. |
| Remote Access (`remote-access`) | 다른 호스트에 접속해 원격 세션과 작업을 수행한다. | 유지 | 접속과 세션 사용의 문제를 해결한다. 사설 네트워크 구성이나 네트워크 장애 진단과 구분된다. |
| Container Runtimes (`container-runtimes`) | 컨테이너와 이미지·프로세스의 실행 기반을 선택한다. | 유지 | 컨테이너를 실행하는 책임을 맡는다. 배치 정책을 다루는 오케스트레이션과 관리 화면인 TUI를 분리한다. |
| Container Orchestration (`container-orchestration`) | 여러 컨테이너 작업을 배치·조정하고 운영 상태를 유지한다. | 유지 | 서비스 배치와 조정이라는 독립 목적이 있다. 전용 스토리지·학습 자료·네트워크 구성요소를 역할 확인 없이 넣지 않는다. |
| Infrastructure as Code (`infrastructure-as-code`) | 인프라 자원을 선언하고 변경 이력을 관리한다. | 유지 | 자원 상태와 프로비저닝을 다룬다. 애플리케이션 빌드·테스트·배포 흐름을 다루는 CI/CD와 구분한다. |
| CI/CD & GitOps (`ci-cd`) | 코드 변경의 빌드·테스트·배포와 GitOps 동기화를 자동화한다. | 유지 | 변경 전달 과정을 운영하는 목적이다. 개발자 개인의 작업 실행이나 인프라 정의와 연결되지만 동일하지 않다. |
| Database Engines (`databases`) | 데이터를 저장하고 질의할 데이터베이스 엔진을 선택한다. | 유지 | 저장·질의·운영 모델을 비교하는 분야다. 접속 클라이언트와 구분하고 검색 기능이 있는 엔진의 중복 역할은 허용한다. |
| Search Engines (`search-engines`) | 데이터를 인덱싱하고 검색 결과를 제공하는 구현을 찾는다. | 경계 검토 | 서버·임베디드 라이브러리·검색 앱의 범위를 명확히 할 필요가 있다. 검색 관련 topic만 가진 데이터셋·학습 자료·브라우저 보조 기능은 제외한다. |
| Observability Platforms & Collectors (`observability-platforms`) | 여러 시스템의 관측 데이터를 수집·집계·분석한다. | 유지 | 서비스 단위의 지속적인 관측이 목적이다. 단일 호스트의 즉시 상태나 개별 로그 파일 분석과 다른 선택 범위를 가진다. |
| Mobile SSH Clients (`mobile-ssh-clients`) | 모바일에서 원격 터미널에 접속할 앱을 찾는다. | 유지 | 모바일 입력·플랫폼·배포 경로가 별도 선택 조건이다. App Store 지표를 사용하므로 GitHub Stars와 직접 비교하지 않는다. |
| Theme Managers (`theme-managers`) | 색상과 테마를 생성·전환·적용하는 도구를 찾는다. | 유지 | 완성된 테마 자산과 테마 관리 동작을 구분한다. 적격 후보가 없으면 빈 결과를 허용하고 분야 삭제나 Stars 하향으로 채우지 않는다. |
| Network Diagnostics (`network-diagnostics`) | 네트워크 경로·연결·DNS·통신 상태를 조사한다. | 유지 | 연결 문제를 확인하는 진단 목적이다. 원격 접속 도구나 VPN 구성 도구와 별도 선택 가치가 있다. |

## 이번에 반영한 수집·분류 변경

### 검색 누락과 오분류를 구분해 수정

대표 저장소의 누락을 HTTP 요청 실패로 일괄 설명하지 않고, 현재 검색식이 저장소의 실제 설명·topic에 맞는지 먼저 대조했다. 다음은 확인한 누락 경로와 보강한 검색 표현이다. 구체적인 검색식과 기존 제외 조건은 [설정 원본](../ecosystems.yml)에 보존한다.

| 분야 | 확인한 문제와 변경 |
|---|---|
| CLI Search & Interaction | fzf의 설명에 있는 `fuzzy finder`를 검색에 반영했다. 에디터 전용 플러그인·개인 설정과 실행 가능한 검색 도구를 구분했다. |
| Version Control Tools | lazygit·GitUI의 설명에 맞는 `git "terminal UI"` 검색을 추가했다. |
| CLI Database Clients | Harlequin의 SQL IDE, rainfrog의 terminal database tool, sqlit의 database TUI 표현을 검색에 반영했다. |
| Application Launchers | `app-launcher` topic과 launcher·productivity 표현을 보강했다. 메타데이터만으로 역할이 드러나지 않는 Quicksilver는 검토된 명시 목록 예외로 다룬다. |
| Terminal System Monitors | 설명에 terminal이라는 단어가 없는 도구도 관련 topic과 system monitor 표현으로 찾도록 보강했다. |
| Theme Managers | 색상 생성 도구를 찾는 topic과 설명 검색을 보강했다. 최소 Stars 기준과 `allow_empty: true`는 함께 유지한다. |
| Network Diagnostics | network diagnostic tool·DNS client·traceroute·네트워크 모니터링의 실제 표현을 보강했다. MTR·Trippy의 잘못된 owner 경로도 교정했다. |
| Agent Tools·MCP Servers | 토큰 사용량을 줄이는 CLI 도구와 Model Context Protocol 서버의 설명을 검색에 반영했다. 도구의 실제 역할과 클라이언트·SDK·문서의 역할을 구분했다. |

명시 목록의 이동 경로도 `TheLocehiliosan/yadm`에서 `yadm-dev/yadm`, `containers/podman`에서 `podman-container-tools/podman`으로 교정했다. 기존 경로와 현재 경로의 GitHub repository ID가 같다는 점을 확인했다.

Language Servers의 클라이언트·설정·명세 문서, Mesh VPN의 컨테이너 네트워크 전용 구현, Container TUI의 비컨테이너 작업 도구 등은 실제 역할을 기준으로 구분했다. 독립 앱이 확장 기능도 제공한다는 이유만으로 일괄 제외하지 않았다.

### 잘못된 결과의 공개를 막는 검증

[수집 구현의 고정 버전](https://github.com/clang-engineer/ecosystem-rankings/blob/77700bcb2df983ad38f25da46561d4926c9d2a4b/docs/manual.md)에 따라 다음 보호를 적용한다. 이는 구현된 정책의 설명이며, 아래 내용 자체가 새 운영 실행의 성공을 뜻하지는 않는다.

- 검색 응답의 `incomplete_results`, 잘못된 항목 형식, 비정상 페이지 결과를 검사한다. 발견·검증 실패로 이전 순위와 이력을 교체하지 않도록 한다.
- `retain_previous: validated`는 같은 분류 정책으로 검증된 이전 항목만 보존한다. 예전 출력에 정책 증거가 없거나 검색·제외 정책이 달라졌다면 이를 자동 복원하지 않는다.
- 갱신하지 못한 이전 항목에는 마지막 관측 시각과 `stale` 상태를 남긴다. 오래된 Stars를 새로운 관측이나 새로운 증가율로 기록하지 않는다.
- 같은 저장소가 여러 분야에 속하면 최종 Stars·관측 시각·기간별 증가량을 일치시킨다. 하루의 관측값을 먼저 확정한 뒤 기간별 값을 계산한다.
- `quality.reject_empty: true`로 예상 밖의 빈 결과를 막고, `quality.max_drop_fraction: 0.5`로 동일 정책에서 항목이 급감하는 경우를 검사한다. 의도적인 정책 변경과 실제 데이터 손실을 구분한다.
- Theme Managers는 적격 후보가 없을 수 있어 `allow_empty: true`를 명시한다. 빈 결과를 채우기 위해 최소 Stars 기준을 자동으로 낮추지 않는다.
- `expected_repositories`는 최종 적격 결과에 대표 저장소가 남아 있는지 검사한다. 이 목록을 수집 시드로 사용하거나 제외·Stars 기준을 우회하지 않는다.
- `owner_refresh_limit: 20`은 부가적인 owner 정보 갱신의 상한이다. 저장소 발견을 대신하는 설정이 아니다.
- 발행 직전에 원격 브랜치의 수집 설정·검증 스크립트·데이터 변경을 확인한다. 실행 중 관련 입력이 바뀌었으면 오래된 결과를 발행하지 않으며, 검사를 마친 브랜치 상태에만 rebase하고 일반 push로 반영한다.

### 정확한 저장소 ID로 제외한 13개

다음 항목은 현재 메타데이터와 필요한 README를 확인한 뒤 해당 분야의 `exclude`에 정확한 저장소 ID로 추가했다. 다른 분야에까지 전역 제외를 적용한 것이 아니다. 광범위한 단어 제외를 늘리는 대신, 확인한 오분류에 한정했다. 변경 내용은 [설정 커밋](https://github.com/clang-engineer/clang-engineer.github.io/commit/3351fbb148d9df0a55cba07b76d0d77d89ce55d8)에서 확인할 수 있다.

| 제외한 분야 | 저장소 | 확인한 역할과 제외 근거 |
|---|---|---|
| Search Engines | [arpit-omprakash/100ProjectsOfCode](https://github.com/arpit-omprakash/100ProjectsOfCode) | 실습 프로젝트 목록이다. 검색 엔진 구현을 제공하는 저장소로 분류하지 않는다. |
| Search Engines | [unsplash/datasets](https://github.com/unsplash/datasets) | 이미지 연구용 데이터셋이다. 데이터를 인덱싱하고 질의하는 엔진과 구분한다. |
| Search Engines | [ChenglongChen/kaggle-CrowdFlower](https://github.com/ChenglongChen/kaggle-CrowdFlower) | 검색 관련성 경진대회의 해법이다. 범용 검색 엔진의 선택 후보와 목적이 다르다. |
| Search Engines | [sethblack/python-seo-analyzer](https://github.com/sethblack/python-seo-analyzer) | 사이트 구조와 검색 최적화 문제를 점검하는 SEO 도구다. |
| Search Engines | [F9y4ng/GreasyFork-Scripts](https://github.com/F9y4ng/GreasyFork-Scripts) | 글꼴 표시와 검색 전환 등을 제공하는 브라우저 사용자 스크립트 모음이다. |
| Search Engines | [iorate/ublacklist](https://github.com/iorate/ublacklist) | 외부 검색 결과에서 특정 사이트를 숨기는 브라우저 확장이다. |
| Search Engines | [hoothin/SearchJumper](https://github.com/hoothin/SearchJumper) | 여러 검색 엔진으로 검색을 전달·전환하는 브라우저 확장이다. |
| Search Engines | [NikolaiT/GoogleScraper](https://github.com/NikolaiT/GoogleScraper) | 기존 검색 엔진의 결과를 수집하는 Python 모듈이다. 자체 검색 엔진과 구분한다. |
| Agent Tools | [google/visualblocks](https://github.com/google/visualblocks) | ML 파이프라인을 작성하는 시각 편집기다. 설명의 no-code graph 표현이 코드 그래프 검색식에 매칭됐지만 에이전트용 코드 이해 도구의 역할은 확인되지 않았다. |
| Agent Tools | [unum-cloud/UForm](https://github.com/unum-cloud/UForm) | 멀티모달 임베딩의 학습·추론 엔진이다. code·graphs라는 입력 종류의 나열이 코드 그래프 검색식에 매칭됐다. |
| Agent Tools | [Mininglamp-OSS/octo-web](https://github.com/Mininglamp-OSS/octo-web) | 에이전트 대화를 표시하는 React·Electron 클라이언트다. codebase·agents라는 설명만으로 외부 작업 보조 도구로 분류할 수 없다. |
| Agent Extensions | [agentplugins/agent-plugins-spec](https://github.com/agentplugins/agent-plugins-spec) | 플러그인 배포 형식의 표준과 스키마를 정의한다. 설치해 쓰는 확장 구현과 구분한다. |
| Agent Extensions | [NirDiamant/Agent_Memory_Techniques](https://github.com/NirDiamant/Agent_Memory_Techniques) | 여러 메모리 기법을 배우는 Jupyter 노트북 교육 자료다. 하나의 재사용 가능한 확장 제품을 선택하는 목록과 목적이 다르다. |

문서나 예제가 함께 있다는 사실만으로 제외하지는 않았다. [Oracle AI Developer Hub](https://github.com/oracle-devrel/oracle-ai-developer-hub)는 실행 가능한 메모리 MCP·CLI 구현을 함께 제공한다. [Claude Code Hooks Mastery](https://github.com/disler/claude-code-hooks-mastery)와 [Claude Code Memory Setup](https://github.com/lucasrosati/claude-code-memory-setup)도 실제 훅·명령을 제공하므로 이번 정확 ID 제외에 넣지 않았다.

### 새로 발견한 네트워크 후보의 역할 확인

첫 재수집 뒤 Network Diagnostics에 새로 들어온 후보도 확인했다. [MasterDnsVPN](https://github.com/masterking32/MasterDnsVPN)은 DNS 터널 VPN이고, [Kula](https://github.com/c0m4r/kula)는 CPU·메모리·디스크·네트워크를 함께 관찰하는 범용 호스트 모니터다. 두 저장소는 해당 분야의 정확 ID 제외에 추가했다.

반대로 [Technitium DNS Server의 DNS Client API](https://github.com/TechnitiumSoftware/DnsServer/blob/master/APIDOCS.md)와 [Hickory의 진단 유틸리티](https://github.com/hickory-dns/hickory-dns/blob/main/util/README.md)는 사용자가 직접 DNS 조회를 수행하는 기능을 제공한다. 서버·SDK 역할도 있다는 이유로 제외하지 않고 Network Diagnostics에 유지했다. 이는 독립 앱의 실제 플러그인 역할을 인정하는 Herdr 판단과 같은 기준이다.

## 검증의 범위와 기준 시점

### 과거 snapshot을 바탕으로 한 분류 점검

일반 분야의 항목 대조에는 **2026-12-13 13:50 KST**에 갱신된 과거 `rankings.json` snapshot을 사용했다. 원본 `updatedAt`은 `2026-12-13T04:50:17.374Z`다. 이 자료의 저장소 설명과 분야 소속을 현행 검색·제외 정책에 대조했으며, 경계 사례는 현재 GitHub 메타데이터와 README로 추가 확인했다.

이 기준 시점은 분류 판단에 사용한 입력 자료의 시점이다. 새 수집 결과의 항목 수나 이후 배포 상태를 나타내지 않는다. 60개 분야의 목적을 모두 검토했다는 범위와, 각 저장소의 모든 기능·설치 가능성을 실행 검증했다는 범위도 구분한다.

### 대표 132개 항목의 독립 발견 검사

수정 전 snapshot에 이미 있었다는 사실만으로 대표 저장소의 발견 가능성을 인정하지 않았다. 2026-12-13에 현행 설정의 `expected_repositories`를 별도로 대조했다.

| 검사 범위 | 점검 당시 결과 |
|---|---|
| 대상 분야 | 58개 GitHub 분야. Theme Managers와 App Store 기반 Mobile SSH Clients는 이 대표 검사 대상에서 제외 |
| 대표 항목 | 132개 분야·저장소 조합, 고유 저장소 130개 |
| 검색 경로 | 73개 조합을 실제 GitHub 제한 검색으로 확인. topic·이름·설명 경로 72개와 tmux의 README 경로 1개 |
| 명시 목록 경로 | 59개 조합의 curated 목록과 현재 저장소 메타데이터 확인 |
| 적격 조건 | 확인 시점의 archived·fork·최소 Stars 위반 없음 |
| 제외 조건 | 현행 제외식 및 추가한 13개 정확 ID 제외와 대표 항목의 충돌 없음 |

검색 검사는 실제 분야 쿼리에 `repo:owner/name`, 최소 Stars, `archived:false`, `fork:false` 조건을 붙여 정확한 저장소 ID가 돌아오는지 확인했다. tmux는 README 검색 결과뿐 아니라 도입부에서 자신을 terminal multiplexer로 설명하는지도 확인했다.

이 검사는 대표 항목의 검색식 매칭과 선별 적격성을 확인한다. 전체 수집의 페이지 처리·최종 출력·배포를 대신하지 않으며, 대표 항목이 존재한다는 사실만으로 나머지 항목의 분류 정확성을 보증하지 않는다.

### Herdr 140개 저장소의 과거 manifest 감사

Herdr 감사의 입력은 일반 분류 점검과 다른 snapshot이다. **2026-12-13 13:20 KST**의 Herdr Plugins 목록 140개 저장소를 대상으로 했다. 원본 `updatedAt`은 `2026-12-13T04:20:31.686Z`이며, 저장소별 결과는 [Herdr manifest 감사 원본](herdr-manifest-audit-2026-12-13.json)에 보존한다.

| 당시 감사 항목 | 결과 |
|---|---|
| 입력 저장소 | 140개 |
| manifest 파일을 확인한 저장소 | 125개 |
| 확인한 manifest 파일 | 총 132개 |
| TOML 파싱·필수 메타데이터 확인 | 확인한 132개 파일 모두 통과 |
| manifest를 찾지 못한 저장소 | 15개 |
| 설치·실행·호환성 테스트 | 수행하지 않음 |

여기서 manifest 파일 132개는 앞 절의 대표 항목 132개와 다른 집계 단위다. 125개라는 값도 새 수집기의 최종 합격 저장소 수가 아니다. 과거 감사는 당시 목록의 manifest 존재·파싱·필수 메타데이터를 확인한 결과이며, 새 validator는 실행 진입점과 배포 경로를 포함한 자체 규칙을 적용한다.

이번 [Herdr validator](https://github.com/clang-engineer/ecosystem-rankings/blob/77700bcb2df983ad38f25da46561d4926c9d2a4b/src/herdr.js)는 루트 또는 하위 디렉터리의 `herdr-plugin.toml`을 읽고 필수 메타데이터와 실행 진입점을 확인한다. fixture·문서용 템플릿을 일반 플러그인과 구분한다. Git tree SHA와 manifest 경로를 기록하고, 해당 tree의 blob 내용을 검사한다. topic은 발견의 단서이며 설치 가능성의 증거를 대신하지 않는다.

따라서 독립 터미널 앱이라는 이유로 플러그인 역할을 부정하지 않는다. 반대로 Herdr를 언급하는 통합 도구라도 해당 manifest가 없으면 이 validator의 적격 플러그인으로 인정하지 않는다. 정적 검증 통과와 실제 설치·버전 호환성 보장은 별개다.

## 남은 분류 경계

**Search Engines**는 검색을 직접 구현하는 서버·라이브러리·애플리케이션을 어디까지 같은 탐색 경로에 둘지 더 명확히 할 필요가 있다. 검색 기능이 있는 데이터베이스나 에이전트용 검색 도구의 중복은 실제 역할이 확인되면 허용한다. 검색과 관련된 데이터셋·학습 자료·브라우저 보조 도구는 엔진 자체와 구분한다. 이번에는 확인된 8개를 정확 ID로 제외했으며, 광범위한 추가 제외나 분야 분할은 결정하지 않았다.

**Other Shell Plugins**는 내용 삭제보다 이름과 탐색 기준의 검토가 우선이다. Bash 프레임워크·줄 편집기·자동완성, Nushell 스크립트·패키지 관리, 여러 셸에서 동작하는 이력·완성 도구가 같은 이름 아래 있다. 호스트와 실제 기능을 함께 표시하거나 이름을 조정하는 방안이 적절한지 검토하되, 여러 셸을 지원한다는 이유로 유효한 도구를 제외하지 않는다.

**Agent Tools와 Agent Extensions**는 작업 보조 역할과 연결·확장 방식이라는 관점이 겹친다. 검색 도구가 MCP 서버나 스킬을 함께 제공하고, 메모리 도구가 플러그인으로 배포될 수 있다. 이 중복은 실제 사용 경로를 보여 줄 수 있으므로 유지한다. 이후에는 각 항목이 어느 역할 때문에 포함되는지 설명을 보강하고, 표준·교육 자료와 실제 실행 기능의 경계를 계속 확인한다.

이 검토는 분야 수의 감축 목표가 아니다. 같은 선택 질문을 불필요하게 반복하는지, 서로 다른 호스트·작업·산출물을 분리해 찾는 데 도움이 되는지를 기준으로 후속 변경을 판단한다.

## 재수집·배포 결과

최종 전체 수집은 2026-12-13 16:31:38 KST에 성공으로 완료됐다. 결과의 `updatedAt`인 `2026-12-13T07:19:03.189Z`는 수집을 시작한 시각이며, 완료 시각과 구분한다. 아래는 실제 실행·출력·배포 확인의 기록이다.

| 확인 대상 | 기록 |
|---|---|
| 전후 비교 기준 snapshot·커밋 | 2026-12-13 15:30:15 KST, `2026-12-13T06:30:15.346Z`. [데이터 커밋](https://github.com/clang-engineer/clang-engineer.github.io/commit/4fff16d8ea664b2c7632e729b23e525764f5321e). 60개 분야 중 CLI Search 5개, Version Control 9개, CLI Database Clients 0개, Theme Managers 0개, Herdr Plugins 138개 |
| 첫 전체 수집 실행·출력 검증 근거 | [수집 #165](https://github.com/clang-engineer/clang-engineer.github.io/actions/runs/49079580537) 성공, [데이터 커밋](https://github.com/clang-engineer/clang-engineer.github.io/commit/0e084ae3d1ca83611238c0b4cbda41409530c1ed). 60개 분야, 대표 132개 조합 모두 포함. GitHub 고유 저장소 3,567개의 적격 조건과 분야 간 관측 일치 확인. Herdr 123개 통과·15개 manifest 부재 제외 |
| 네트워크 경계 보완 후 재수집 | [수집 #166](https://github.com/clang-engineer/clang-engineer.github.io/actions/runs/49081132749) 성공, [최종 데이터 커밋](https://github.com/clang-engineer/clang-engineer.github.io/commit/9904816f5d5562314271e6126a69e2c4b0fe9903). 60개 분야, GitHub 분야별 항목 3,941개·고유 저장소 3,565개. 대표 132개 조합 모두 포함, 중복 ID·최소 Stars·archived·fork·명시 제외 위반 및 분야 간 Stars·관측일·기간별 값 불일치 없음. 이전 수집값으로 표시한 항목은 0개 |
| 최종 Herdr 검증 | 123개 통과, manifest가 없는 15개 제외. 119개는 동일 Git tree의 이전 검증 증거를 재사용. 출력 123개 모두 유효한 검증 종류·tree SHA·manifest 경로를 갖춤 |
| 같은 수정본의 CI 결과 | Collector 테스트 71개 통과. [GitHub Actions Test #110](https://github.com/clang-engineer/ecosystem-rankings/actions/runs/49079036297) 성공. Viewer의 이전 수집값 표시·관측일 기준 월평균·빈 분야 문구와 발행 시 브랜치 변경 방어도 별도 확인 |
| 첫 수집 결과의 배포 및 공개 화면 확인 | [사이트 배포](https://github.com/clang-engineer/clang-engineer.github.io/actions/runs/49080733580) 성공. 공개 페이지에서 CLI Search 7개와 DB 도구 7개, 분야 선택 및 월평균 Stars 정렬을 직접 확인 |
| 최종 배포 확인 | [사이트 배포 #4665](https://github.com/clang-engineer/clang-engineer.github.io/actions/runs/49082505713) build·deploy 성공. 배포 커밋 `fbcd95e5e87bd13d0f1b6810d3015a2af5773e2a`는 최종 데이터 커밋의 후속 문서 변경 3개를 포함하며 Radar 데이터·설정은 같음. 2026-12-13 16:37:36 KST 배포 성공 로그 확인. 공개 페이지를 새로 열어 Network Diagnostics 14개 및 MTR·Trippy 표시, MasterDnsVPN·Kula 제외를 직접 확인 |

### 수정 전후의 주요 분야

전후 비교는 위에 명시한 15:30:15 KST snapshot과 최종 데이터 커밋을 기준으로 한다. 숫자는 해당 분야의 저장소 수다.

| 분야 | 수정 전 | 최종 결과 | 주요 변화 |
|---|---:|---:|---|
| CLI Search & Interaction | 5 | 7 | fzf·skim·fzy 복구, 편집기 전용 vim-clap 제외 |
| Version Control Tools | 9 | 11 | lazygit·GitUI 복구 |
| CLI Database Clients | 0 | 7 | Harlequin·rainfrog·sqlit 등 발견 |
| Theme Managers | 0 | 1 | 기존 최소 Stars 기준을 충족하는 Matugen 발견 |
| Application Launchers | 13 | 18 | Wox·Seelen-UI·Vicinae·Cerebro·Quicksilver 포함 |
| Terminal System Monitors | 4 | 6 | bottom·macmon 포함 |
| Network Diagnostics | 6 | 14 | MTR·Trippy 등 발견 경로 보강, DNS 터널 VPN·범용 호스트 모니터 제외 |
| Herdr Plugins | 138 | 123 | 실제 manifest 검증을 통과한 저장소만 발행 |

최종 수집의 collector 단계는 12분 22.850초, API 요청 581회였고 재시도 대기는 없었다. 검색 요청 간 대기는 457.122초다. Herdr 검증은 40.342초·142회 요청으로 완료했다. 이 수치는 이번 실행의 측정값이며 다음 실행의 소요 시간이나 API 사용량을 보장하지 않는다.
