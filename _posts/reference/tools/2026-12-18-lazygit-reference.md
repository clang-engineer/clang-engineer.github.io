---
title: "LazyGit Cheatsheet"
description: "Git 작업을 TUI에서 빠르게 처리하는 도구."
date: "2026-12-18 00:00:00 +0900"
categories: ["reference", "cheatsheet"]
tags: ["lazygit"]
permalink: "/reference/tools/lazygit/"
render_with_liquid: false
---

> Git TUI. `git add -p`, `git log --graph`, `git rebase -i`, `git stash` 같은 작업을 키 한두 번으로.
> CLI git 명령을 외우지 않아도 거의 모든 워크플로가 가능.
> 공식: https://github.com/jesseduffield/lazygit

## 전체 구조 — 무엇을 조작하는가?

```text
Git Repository
    │
    ├─ Working Tree ── Stage ──> Index ── Commit ──> History
    │       │                     │                   │
    │       └──── Stash (임시 보관)                   └─ Branch / Remote
    │
    └─ LazyGit TUI : 패널로 대상 선택 → 키로 작업 수행
        ├─ Files    : Working Tree / Index [1]
        ├─ Commits  : Commit / History     [1]
        ├─ Branches : Branch / Remote      [1]
        ├─ Stash    : 임시 보관·복원       [1]
        └─ Main View: 선택 대상의 상세·Diff

작업 흐름 예시 [2] → 설정·진단 [3]
```

**Git 상태(Working Tree·Index·Commit)를 이해한 뒤 패널(대상)을 선택하고, 그 안에서 동작을 고른다.** 같은 키도 패널에 따라 의미가 달라진다. `?`로 현재 패널의 키맵을 확인한다. 아래 키는 기본 설정 기준이며 실제 설정과 버전에 따라 다를 수 있다.

## 키를 읽는 법

```text
1..5 / ← → : 패널 선택
[ / ]     : 패널 내부 탭 전환
Space     : 현재 패널의 대상에 동작 (Stage / Checkout / Apply 등)
Enter     : 선택 대상의 세부 화면으로 이동
?         : 현재 컨텍스트의 키 확인
```

`c`와 `C`처럼 대소문자가 다른 동작을 가리키기도 한다. Files의 Stage는 Working Tree의 변경을 Index에 올리는 동작이며, Commit은 Index의 스냅샷을 기록한다. 상세한 Git 상태 모델은 [Git 치트시트](2026-12-18-git-reference.md)를 참고한다.

## 1. 패널별 동작 — 대상에 맞는 키

### 전역

| 키 | 동작 |
|----|------|
| `?` | 현재 패널 도움말 (가장 좋은 학습 자료) |
| `1`~`5` / `←` `→` | 패널 직접 점프 / 이전·다음 패널 |
| `[` `]` | 패널 **안의 탭** 전환 (Branches: Local↔Remotes↔Tags 등) |
| `R` | 새로고침 (대문자) |
| `/` | 검색 |
| `:` | 커스텀 명령(셸) 실행 |
| `+` / `_` | 화면 모드 전환 (normal/half/full) |
| `Esc` | 취소/뒤로 |
| `q` | 종료 |

### Files 패널 (스테이징)

| 키 | 동작 |
|----|------|
| `Space` | 파일 스테이지 토글 |
| `a` | 모든 변경 스테이지 토글 |
| `Enter` | 파일 열어 hunk/line 단위 스테이지 |
| `c` | 커밋 (한 줄 메시지) |
| `C` | $EDITOR로 커밋 (멀티라인) |
| `A` | amend (마지막 커밋에 추가) |
| `d` | 변경 폐기 |
| `D` | reset (전체 폐기) |
| `s` | stash |
| `e` | $EDITOR로 파일 열기 |
| `=` / `-` | 모든 폴더 열기/닫기 |

### Branches 패널

| 키 | 동작 |
|----|------|
| `Space` | 체크아웃 |
| `n` | 새 브랜치 |
| `d` | 브랜치 삭제 |
| `r` | 체크아웃된 브랜치를 선택 브랜치 위로 rebase |
| `M` | 선택 브랜치를 현재로 merge |
| `f` | fast-forward (체크아웃 없이) |
| `R` | 이름 변경 |
| `P` / `p` | Push / Pull (전역 키) |

### Branches 패널 내부 탭 (Local / Remotes / Tags)

Branches 패널(3번)은 안에 탭 3개를 가진다. Local Branches는 **로컬만** 보여준다 (의도된 분리).

| 키 | 동작 |
|----|------|
| `[` `]` | 패널 내 탭 순환 (Local ↔ Remotes ↔ Tags) — **remote 브랜치는 여기 있다** |

remote 브랜치 checkout: Remotes 탭 → remote(`origin`) 선택 → `Enter` → 브랜치 목록 → `Space`(로컬 tracking 브랜치 생성).
목록에 새 브랜치가 없으면 Remotes에서 remote를 선택하고 `f`로 fetch한다. 현재 기본 `F`는 fork remote 추가다.

> "remote 브랜치가 안 보인다"는 Branches 패널(3)에서 `]`(다음 탭)로 Remotes 탭에 넘어가면 된다. Local Branches 탭은 로컬만 보여준다.

### Commits 패널

| 키 | 동작 |
|----|------|
| `Enter` | 커밋 상세 / 파일별 diff |
| `Space` | 그 커밋으로 체크아웃 |
| `r` | 메시지 reword (HEAD가 아니어도 됨) |
| `e` | 그 커밋 edit (인터랙티브 리베이스 자동) |
| `d` | 커밋 drop |
| `s` | squash (위 커밋과 합치기) |
| `f` | fixup |
| `Ctrl+J` / `Ctrl+K` | 커밋 위/아래 이동 (재정렬) |
| `g` | reset to (이 커밋으로 reset) |
| `C` | 커밋 복사 (cherry-pick 마크) |
| `V` | 복사한 커밋 붙여넣기 (cherry-pick 적용) |
| `y` | 커밋 정보 복사 |
| `Ctrl+S` | 로그 필터 모드 |

> `g` reset은 현재 체크아웃된 브랜치 포인터를 선택 커밋으로 옮긴다. hard 모드를 고르면 미커밋 변경도 제거되므로 실행 전 대상 브랜치와 `git status`를 확인한다. 실수했다면 `git reflog show <branch>`에서 reset 직전 SHA를 찾아 복구한다.

### Stash 패널

| 키 | 동작 |
|----|------|
| `Space` | apply |
| `g` | pop |
| `d` | drop |

## 2. 작업 흐름 — 기능을 조합하는 예시

### 1. Hunk 단위 커밋 — 일부 변경만 기록

파일 전체가 아니라 선택한 Hunk만 **Index에 올려 Commit**하는 흐름이다.

1. Files 패널에서 파일 위에 커서
2. `Enter`로 들어가서 hunk별 `Space`
3. 더 잘게 쪼개고 싶으면 `Enter`(line mode)에서 `Space`
4. `Esc`로 나와서 `c` → 메시지 → Enter

### 2. 인터랙티브 리베이스 — 기존 이력 재작성

선택한 Commit을 기준으로 이후 이력을 수정한다. 공유된 Commit은 SHA가 바뀔 수 있으므로 주의한다.

1. Commits 패널에서 베이스 커밋 위에 커서 → `e`
2. 각 커밋에 `s`(squash) / `f`(fixup) / `d`(drop) / `r`(reword)
3. 진행/중단/건너뛰기가 필요하면 `m`으로 merge/rebase options를 열어 선택

### 3. 충돌 해결

머지/리베이스 중 충돌 → Files 패널에 충돌 파일 → `Enter`로 hunk 보면서
`Space`(커서 위치 hunk 채택) / `b`(양쪽 다 채택), `←`/`→`로 conflict 이동. (`ours`/`theirs` 전용 키는 없음)

### 4. 멀티라인 커밋 메시지

`C` (대문자) → `$EDITOR`(=nvim) 열림 → 정상 커밋 작성.

### 5. 브랜치 관계 / 병합 여부 진단

| 목적 | 방법 | 해석 |
|------|------|------|
| 전체 관계 확인 | Status에서 `a` (`A`는 역순) | 모든 브랜치의 분기·병합 지점을 그래프로 표시 |
| upstream 관계 | Branches의 `✓`, `↑N`, `↓N` | 해당 브랜치와 원격 upstream의 동기화 상태 |
| main보다 뒤처진 정도 | `showDivergenceFromBaseBranch: arrowAndNumber` | 가장 가까운 main branch 대비 `↓N` 표시 |
| 특정 브랜치 로그 | Branches에서 `/` 검색 → `Enter` | 선택한 브랜치의 커밋 표시 |
| GitHub PR 상태 | Branches의 PR 아이콘 | 보라색은 merged (`gh auth login` 필요) |

커밋 색상은 green = `git.mainBranches` 중 하나에 포함, yellow = 미포함이지만 upstream에 push됨,
red = 미포함이고 아직 push되지 않음을 뜻한다.

> 커밋 색상과 그래프는 커밋 조상 관계를 보여준다. 따라서 regular merge와 fast-forward는 판별할 수 있지만,
> 원래 커밋 SHA를 보존하지 않는 squash/rebase merge의 완료 여부는 PR 상태 등으로 확인해야 한다.

## 3. 설정과 진단

### 설정 (`~/.config/lazygit/config.yml`)

```yaml
gui:
  showFileTree: true
  expandFocusedSidePanel: true
  nerdFontsVersion: "3"
  theme:
    activeBorderColor: [cyan, bold]
  # 브랜치 패널에 가장 가까운 main branch 대비 behind 숫자 표시
  showDivergenceFromBaseBranch: arrowAndNumber
git:
  paging:
    colorArg: always
    pager: delta --dark --paging=never
```

기본 `git.mainBranches`는 `[master, main]`이다. 프로젝트의 실제 main branch가 다를 때만 변경한다.
시작 화면을 대시보드 대신 전체 브랜치 그래프로 바꾸려면 `gui.statusPanelView: allBranchesLog`를 추가한다.

LazyVim 통합 설정은 https://github.com/clang-engineer/dotfiles/blob/main/nvim/lazy/lua/plugins/lazygit.lua 참고
(Windows에서 nvim-remote editPreset 비활성화 처리).

### 트러블슈팅

| 문제 | 해결 |
|------|------|
| 실행 안 됨 | Git 리포지토리 내부에서 실행 |
| 한글/아이콘 깨짐 | NerdFont 사용 |
| diff 색상 이상 | `config.yml` pager 설정 (delta 미설치 시 제거) |

커밋 실패가 메시지 규칙처럼 보여도 Git Hook의 **첫 에러**부터 구분한다. 같은 오류가 셸의 `git commit`에서도 재현되면 LazyGit 키 문제가 아니다. `lazygit --debug`로 시작하고 별도 터미널에서 `lazygit --logs`를 확인하면 실행한 Git 명령과 Hook 실패 단계를 볼 수 있다. 예컨대 `Failed to parse .pre-commit-config.yaml`이면 `commit-msg` 형식을 바꾸기 전에 YAML의 해당 줄을 고친다. 쉼표·콜론을 포함한 명령형 `entry:` 값은 YAML 문자열로 인용한다:

```yaml
entry: "ruby -ryaml -e 'ARGV.each { |f| YAML.safe_load_file(f, aliases: true) }' --"
```

Hook이 사용하는 설정과 실제 파서로 문법을 먼저 확인하고, 메시지 검사는 파싱 오류가 해결된 뒤 별도로 판단한다. 개인 Hook 경로나 실무 저장소 이름은 공개 레시피에 넣지 않는다.

## 더 보기

- `?` (lazygit 안에서)
- 키바인딩 전체: https://github.com/jesseduffield/lazygit/blob/master/docs/keybindings/Keybindings_en.md
