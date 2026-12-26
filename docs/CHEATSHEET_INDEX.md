# Cheatsheets

도구의 목적·원리·구조·기능과 명령어의 공통 패턴을 함께 이해해, 외우지 않고도 사용법을 유추할 수 있도록 만든 압축 레퍼런스.

원본 폴더: [`_posts/cheatsheets/`](../_posts/cheatsheets/).

작성 기준: [Cheatsheet 작성 원칙](CHEATSHEET_GUIDELINES.md). 전체 명세와 최신 옵션은 각 도구의 공식 문서를 참고한다.

## 사용법

```
1단계: 도구 지도 / tools-dictionary → 어떤 문제를 해결하는가?
2단계: 개별 cheatsheet → 어떻게 동작하며 어떤 대상에 어떤 문법을 적용하는가?
3단계: 공식 문서 / tldr → 추가 옵션과 실제 예제가 필요한가?
```

**도구 이름을 모르더라도 작업 목적에서 출발할 수 있도록** [CLI 도구 발견 지도](../_posts/reference/tools/2026-12-18-tools-dictionary-reference.md)가 연결한다. 개별 명령어의 전체 옵션은 공식 문서에서 확인한다.

## 콘텐츠 소유권

도구 자체의 소개·작동 원리·구조·기능·명령어 문법은 기본적으로 도구별 기존 치트시트 하나에 통합한다.
전체 옵션과 일반 사용법을 공식 문서 대신 복제하지 않는다.

블로그는 치트시트 외에도 범용 기술 개념·도구 간 비교·적용 경험·실전 문제 해결, dotfiles는 실제 설정과 재현을 담당한다.
도구 선택과 대체·보완 관계는 블로그 Devkit 탭의 공통 도구 지도에서 관리한다.

## 도구 발견 지도

| 파일 | 설명 |
|------|------|
| [CLI 도구 발견 지도](../_posts/reference/tools/2026-12-18-tools-dictionary-reference.md) | 작업 목적별 CLI 발견 지도 — 도구 역할·대체/보완·파이프라인 |

## 에디터 & TUI

| 파일 | 설명 |
|------|------|
| [vim.md](../_posts/cheatsheets/2026-12-18-vim-reference.md) | Vim Operator·Motion·Text Object 조합 문법과 화면·명령줄 영역 구분 |
| [lazyvim.md](../_posts/cheatsheets/2026-12-18-lazyvim-reference.md) | LazyVim Leader 그룹·키맵 문법 |
| [lazygit.md](../_posts/cheatsheets/2026-12-18-lazygit-reference.md) | LazyGit 패널별 키의 의미 |
| [tmux.md](../_posts/cheatsheets/2026-12-18-tmux-reference.md) | tmux 대상 계층·명령 문법·세션 유지 |
| [ghostty.md](../_posts/cheatsheets/2026-12-18-ghostty-reference.md) | Ghostty 창·탭·분할의 관계 |
| [yazi.md](../_posts/cheatsheets/2026-12-18-yazi-reference.md) | Yazi — Rust TUI 파일 매니저 |
| [lazy.nvim](../_posts/cheatsheets/2026-06-19-lazy-nvim-plugin-spec-fields.md) | 플러그인 spec의 로드 조건·라이프사이클·의존성 필드. |
| [sesh](../_posts/cheatsheets/2026-07-12-sesh-tmux-session-picker.md) | tmux 세션 탐색·생성·전환과 picker 구성. |
| [Neovim](../_posts/cheatsheets/2026-12-18-neovim-reference.md) | 내장 API·Lua Runtime·RPC·LSP와 확장 구조 |
| [Windows Terminal](../_posts/cheatsheets/2026-12-18-windows-terminal-reference.md) | 창·탭·분할·프로필과 키 바인딩 |
| [Herdr](../_posts/cheatsheets/2026-12-19-herdr-reference.md) | 에이전트 상태·워크스페이스와 세션 지속 |
| [Zellij](../_posts/cheatsheets/2026-12-19-zellij-reference.md) | 세션·레이아웃·모드와 터미널 작업 관리 |

## 테마 & 외형

| 파일 | 설명 |
|---|---|
| [tinty.md](../_posts/cheatsheets/2026-12-18-tinty-reference.md) | Tinty — Scheme 공급·탐색·생성·적용·Hook과 도구별 색상 연결 |

## 검색·HTTP·작업 실행·측정

| 파일 | 설명 |
|---|---|
| [rg.md](../_posts/cheatsheets/2026-12-18-rg-reference.md) | ripgrep 검색 범위·패턴·출력의 조합 |
| [httpie.md](../_posts/cheatsheets/2026-12-18-httpie-reference.md) | HTTPie 요청 구분자·헤더·JSON 필드 |
| [just.md](../_posts/cheatsheets/2026-12-18-just-reference.md) | just Recipe·인자·의존성 |
| [fd](../_posts/cheatsheets/2026-12-18-fd-reference.md) | 파일·디렉터리 탐색과 조건 조합 |
| [curl](../_posts/cheatsheets/2026-12-19-curl-reference.md) | HTTP 요청 조립과 응답·연결 진단 |
| [jq](../_posts/cheatsheets/2026-12-19-jq-reference.md) | JSON 입력을 필터로 조합하는 구조화 데이터 처리 |
| [ast-grep](../_posts/cheatsheets/2026-12-19-ast-grep-reference.md) | 구문 트리 기반 코드 검색·규칙 적용·치환 |

## 셸

| 파일 | 설명 |
|------|------|
| [shell.md](../_posts/cheatsheets/2026-12-18-shell-reference.md) | Bash 명령 해석·확장·실행·작업 제어 |
| [zsh.md](../_posts/cheatsheets/2026-12-18-zsh-reference.md) | Zsh ZLE·History·Glob·환경의 관계 |
| [fish.md](../_posts/cheatsheets/2026-12-18-fish-reference.md) | Fish 자동 제안·Tab 목록 검색·Shift-Tab fzf 문맥 완성·리스트 문법·설정과 키 바인딩 |
| [nushell.md](../_posts/cheatsheets/2026-12-18-nushell-reference.md) | Nushell 테이블·레코드 파이프라인, 외부 명령 경계, 별칭과 설정 |
| [atuin.md](../_posts/cheatsheets/2026-12-18-atuin-reference.md) | Atuin 구조화 shell history 검색 |
| [fzf.md](../_posts/cheatsheets/2026-12-18-fzf-reference.md) | fzf 범용 fuzzy finder |
| [navi.md](../_posts/cheatsheets/2026-12-18-navi-reference.md) | navi 작업 템플릿·동적 인자·명령 완성 |
| [zoxide.md](../_posts/cheatsheets/2026-12-18-zoxide-reference.md) | zoxide 방문 기반 디렉터리 점프 |
| [powershell.md](../_posts/cheatsheets/2026-12-18-powershell-reference.md) | PowerShell 객체 파이프라인·Verb-Noun 문법 |
| [direnv](../_posts/cheatsheets/2026-02-21-direnv.md) | 디렉터리별 환경변수 로드·해제와 .envrc 관리. |

## 시스템 & 서버

| 파일 | 설명 |
|------|------|
| [localsend.md](../_posts/cheatsheets/2026-12-18-localsend-reference.md) | LocalSend — 기기 선택·IP 직접 지정·파일 및 텍스트 송수신 |
| [ssh.md](../_posts/cheatsheets/2026-12-18-ssh-reference.md) | 인증·설정 선택, 옵션 구분, 포트 포워딩·백그라운드, scp/rsync |
| [xxh.md](../_posts/cheatsheets/2026-12-18-xxh-reference.md) | xxh — SSH 위의 셸·플러그인 배포·HOME 격리·로컬/원격 상태 관리 |
| [systemd.md](../_posts/cheatsheets/2026-12-18-systemd-reference.md) | systemd 서비스/타이머 관리 + journalctl 로그 |
| [mole.md](../_posts/cheatsheets/2026-12-18-mole-reference.md) | Mole — macOS 디스크 분석·정리·앱 제거와 삭제 전 검토 |
| [logrotate](../_posts/cheatsheets/2025-02-19-logrotate.md) | 로그 파일 회전·압축·보관과 설정 검증. |
| [sc / nssm](../_posts/cheatsheets/2021-10-14-service-manage.md) | Windows 서비스 등록·시작·중지·삭제·조회. |
| [WireGuard](../_posts/cheatsheets/2026-12-19-wireguard-reference.md) | 피어·키·가상 인터페이스와 터널 연결 |
| [Tailscale](../_posts/cheatsheets/2026-12-19-tailscale-reference.md) | 기기 등록·직접 연결·라우팅과 진단 |
| [Docker](../_posts/cheatsheets/2026-12-19-docker-reference.md) | 이미지·컨테이너·볼륨과 Compose 상태 관리 |
| [Mosh](../_posts/cheatsheets/2026-12-19-mosh-reference.md) | SSH 부트스트랩과 UDP 기반 원격 터미널 |

## 브라우저

| 파일 | 설명 |
|------|------|
| [chrome.md](../_posts/cheatsheets/2026-12-18-chrome-reference.md) | Chrome macOS 단축키 — 창·탭·북마크·개발 도구 |
| [Chrome DevTools](../_posts/cheatsheets/2026-12-19-chrome-devtools-reference.md) | 브라우저 관찰·제어 모델, DOM·Network·JS 디버깅·성능·재현 |
| [Playwright](../_posts/cheatsheets/2026-12-19-playwright-reference.md) | 브라우저 자동화·테스트·실행 추적 |

## macOS 창 관리·자동화

| 파일 | 설명 |
|------|------|
| [aerospace.md](../_posts/cheatsheets/2026-12-18-aerospace-reference.md) | macOS 타일링 WM |
| [Hammerspoon](../_posts/cheatsheets/2026-07-03-hammerspoon-basics.md) | Lua 기반 자동화, init.lua·hs API·IPC. |
| [Rectangle](../_posts/cheatsheets/2026-07-03-rectangle-app-basics.md) | 창 분할·스냅·단축키와 설정. |
| [Karabiner-Elements](../_posts/cheatsheets/2026-07-03-karabiner-elements-macos-keymap.md) | macOS 키 입력 리맵과 Simple·Complex Modifications. |

## 웹 UI

| 파일 | 설명 |
|------|------|
| [font-awesome.md](../_posts/cheatsheets/2026-12-18-font-awesome-reference.md) | Font Awesome Pack·Family·Style과 웹 아이콘 선택 |

## 데이터

| 파일 | 설명 |
|------|------|
| [logstash.md](../_posts/cheatsheets/2026-12-18-logstash-reference.md) | Logstash 이벤트 수집·변환·출력 파이프라인 |
| [elasticsearch.md](../_posts/cheatsheets/2026-12-18-elasticsearch-reference.md) | Elasticsearch 분산 저장·검색·운영 |
| [kibana.md](../_posts/cheatsheets/2026-12-18-kibana-reference.md) | Kibana 데이터 탐색·KQL·시각화·대시보드 |
| [harlequin.md](../_posts/cheatsheets/2026-12-18-harlequin-reference.md) | Harlequin 기본 조작·SQL 실행·결과 내보내기·PostgreSQL DB 선택·Adapter 진단 |
| [vertica.md](../_posts/cheatsheets/2026-12-18-vertica-reference.md) | Vertica 세션·스키마·유효 권한·작업용/임시 테이블·분석과 진단 |
| [pg_dump / pg_restore](../_posts/cheatsheets/2025-01-14-postgresql-pgdump.md) | PostgreSQL 논리 백업·복원과 아카이브 형식. |

## Git & 버전 관리

| 파일 | 설명 |
|------|------|
| [git.md](../_posts/cheatsheets/2026-12-18-git-reference.md) | Git Working Tree·Index·Repository 상태 변화 |
| [gh.md](../_posts/cheatsheets/2026-12-18-gh-reference.md) | GitHub CLI — 저장소 브라우저 열기·PR·이슈·Actions·릴리스 |
| [jj.md](../_posts/cheatsheets/2026-12-18-jj-reference.md) | Jujutsu(jj) — change, revision, operation log 및 Git 원격 연동 |
| [chezmoi.md](../_posts/cheatsheets/2026-12-18-chezmoi-reference.md) | chezmoi — dotfiles 관리 |
| [git-delta](../_posts/cheatsheets/2026-08-12-git-delta-pager.md) | Git diff의 렌더링·pager·옵션 조합. |

## 보안 & 비밀정보

| 파일 | 설명 |
|------|------|
| [age.md](../_posts/cheatsheets/2026-12-18-age-reference.md) | age 공개키·개인키로 파일 전체 암호화·복호화 |
| [sops.md](../_posts/cheatsheets/2026-12-18-sops-reference.md) | SOPS + age로 설정 파일을 암호화해 Git에서 관리 |

## 개발 도구

| 파일 | 설명 |
|------|------|
| [mise.md](../_posts/cheatsheets/2026-12-18-mise-reference.md) | mise — 다언어 런타임 버전 관리 |
| [uv.md](../_posts/cheatsheets/2026-12-18-uv-reference.md) | uv — Python package/project manager |
| [taskwarrior.md](../_posts/cheatsheets/2026-12-18-taskwarrior-reference.md) | Taskwarrior 3.5 — 태스크 관리 |
| [claude-code.md](../_posts/cheatsheets/2026-12-18-claude-code-reference.md) | Claude Code CLI |
| [opencode.md](../_posts/cheatsheets/2026-12-18-opencode-reference.md) | opencode — 터미널 AI 코딩 에이전트 |
| [pi.md](../_posts/cheatsheets/2026-12-21-pi-reference.md) | Pi — 모델·도구·세션·확장 |
| [omp.md](../_posts/cheatsheets/2026-12-18-omp-reference.md) | OMP — 모델·계획·도구 승인·세션 운영 |
| [graphify.md](../_posts/cheatsheets/2026-12-18-graphify-reference.md) | Graphify — 코드 관계 탐색과 그래프 갱신 |
| [Homebrew Bundle](../_posts/cheatsheets/2026-07-03-homebrew-brewfile-bundle.md) | Brewfile 선언·덤프·설치·검증·정리. |
| [코딩 에이전트 보조 도구](../_posts/cheatsheets/2026-12-18-coding-agent-tools-reference.md) | Context7·Graphify·RTK·Ponytail의 역할과 사용 흐름 |
| [Codex CLI](../_posts/cheatsheets/2026-12-19-codex-cli-reference.md) | 세션·도구 호출·권한과 작업 재개 |
| [act](../_posts/cheatsheets/2026-12-19-act-reference.md) | GitHub Actions 워크플로의 로컬 실행·검증 |

## 블로그로 이동한 주제

- [hyperfine 반복 벤치마크](https://github.com/clang-engineer/clang-engineer.github.io/blob/main/_posts/reference/tools/2026-10-31-hyperfine-benchmark-methodology.md)
- [Hammerspoon 이벤트 자동화](https://github.com/clang-engineer/clang-engineer.github.io/blob/main/_posts/reference/tools/2026-10-31-hammerspoon-event-automation.md)

## 문서 경계

명령어 목록을 다시 만들지 않는다. **고유한 문법·상태 모델·조합 규칙**이 없는 내용은 공식 문서나 해당 도구의 개별 문서로 연결한다. Chrome 창 미표시 문제와 PyPI Trusted Publishing 절차는 블로그의 문제 해결·운영 가이드에서 관리한다. ccusage의 상세 명령은 공식 문서를 참고한다.

## 목록 원본

`catalog.json`은 블로그가 사용하는 목록과 참고 링크의 원본이다. 블로그는 이 데이터를 가져와 자체 화면에서 표시한다.
