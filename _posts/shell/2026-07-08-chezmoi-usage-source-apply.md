---
title       : "chezmoi 사용법 — 소스 표현과 apply 흐름"
description : "chezmoi의 source·target·destination과 마지막 적용 기록의 관계를 이해하고, status·diff·apply·re-add로 설정 변경을 관리하는 흐름을 설명한다."
date        : 2026-07-08 11:00:00 +0900
updated     : 2026-12-03 19:26:00 +0900
categories  : [shell, "셸·스크립팅"]
tags        : [dotfiles, chezmoi, template, guide]
pin         : false
hidden      : false
---

chezmoi를 처음 쓰면 `~/.zshrc`를 고쳤는데 왜 원본이 바뀌지 않는지, 반대로 저장소의 파일을 고쳤는데 왜 홈에는 바로 반영되지 않는지 헷갈리기 쉽다. chezmoi는 파일을 양방향으로 동기화하는 도구가 아니다. **원본으로부터 이 머신의 결과를 계산하고, 그 결과를 홈에 적용하는 도구**다.

> 명령·파일명 규칙·템플릿 함수의 전체 목록은 [devkit chezmoi Cheatsheet](https://github.com/clang-engineer/devkit/blob/main/reference/cheatsheets/chezmoi.md)에서 계속 관리한다. 이 글은 목록 대신 source에서 destination으로 가는 흐름과 그 이유에 집중한다.

선택 기준이 먼저 필요하다면 [chezmoi vs 심링크](./2026-07-08-chezmoi-vs-symlink-dotfiles.md)를 참고하자.

## 소스 표현 — 파일이 어디에, 어떤 이름으로 사는가

chezmoi를 이해할 때는 파일 하나를 세 상태로 나눠 보면 된다.

```text
source state                  target state                 destination state
git으로 추적하는 원본   →    이 머신용으로 계산한 결과   →    홈에 실제로 존재하는 파일
dot_gitconfig.tmpl            렌더된 .gitconfig            ~/.gitconfig
                              chezmoi diff로 비교           chezmoi apply로 반영
```

**source state**는 사람이 관리하고 git으로 공유하는 원본이다. 기본 소스 디렉토리는 `~/.local/share/chezmoi`이며, 실제 위치가 설정에 따라 달라질 수 있어도 역할은 같다. `dot_gitconfig.tmpl`에서 `dot_`은 destination 이름의 선행 `.`을, `.tmpl`은 렌더가 필요한 템플릿임을 나타낸다.

**target state**는 source에 현재 머신의 데이터를 넣어 계산한 결과다. 별도로 손으로 관리할 두 번째 원본이 아니라, "이 머신의 홈은 이렇게 되어야 한다"는 chezmoi의 계산 결과다.

**destination state**는 `~/.gitconfig`처럼 프로그램이 실제로 읽는 홈의 파일이다. `chezmoi apply`는 target을 destination에 쓰는 단방향 작업이다. 따라서 destination을 직접 고친 내용은 source로 자동 역전파되지 않는다.

이 구분만 잡으면 편집 원칙도 자연스럽다.

```text
source를 편집한다 → target 결과를 확인한다 → destination에 apply한다
```

## 템플릿 — 실제로 분기하기

현실적인 예로 회사 머신과 개인 머신에서 Git email만 다르게 써 보자. 두 개의 완성된 `.gitconfig`를 따로 관리하는 대신 source에는 의도가 담긴 `dot_gitconfig.tmpl` 하나를 둔다.

{% raw %}
```gotmpl
[user]
    name = Example Developer
{{- if eq .chezmoi.hostname "work-laptop" }}
    email = developer@work.example.com
{{- else }}
    email = developer@example.com
{{- end }}
```
{% endraw %}

회사 머신에서 target을 계산하면 조건문은 사라지고 회사 email만 남는다. 개인 머신에서는 개인 email만 남는다. 어느 쪽이든 destination인 `~/.gitconfig`는 Git이 읽을 수 있는 평범한 파일이다. 런타임에 분기 기능이 없는 설정 파일도 머신별로 만들 수 있는 이유가 여기에 있다.

중요한 점은 template 자체가 destination으로 복사되는 게 아니라는 것이다. source는 조건을 보존하고, target은 현재 머신에서 결정된 값만 가지며, destination은 apply 당시의 target을 복사해 가진다.

## 명령 흐름 — init에서 apply까지

기존 `~/.gitconfig`를 처음 편입해 두 머신에서 재사용하는 흐름을 끝까지 따라가 보자.

### 1. 기존 파일을 source로 가져온다

```sh
chezmoi init
chezmoi add ~/.gitconfig
chezmoi chattr +template ~/.gitconfig
```

`add`는 현재 destination을 source로 가져오는 **한 번의 스냅샷**이다. 이후 두 파일이 자동으로 연결되는 것은 아니다. 템플릿 속성을 붙인 다음에는 `chezmoi edit ~/.gitconfig`으로 source를 열어 위의 분기문을 작성한다.

### 2. target을 검토하고 destination에 적용한다

source를 바꿨다고 홈 파일이 즉시 바뀌면, 잘못된 템플릿이 셸이나 Git 설정을 바로 망가뜨릴 수 있다. 그래서 먼저 현재 target과 destination의 차이를 확인한다.

```sh
chezmoi diff ~/.gitconfig
chezmoi apply ~/.gitconfig
```

`diff`는 "source 파일과 destination의 문자 차이"가 아니라 **렌더를 마친 target과 현재 destination의 차이**를 보여준다. 검토한 결과가 의도와 같을 때만 apply한다. 이 한 단계가 source와 destination이 분리된 구조의 번거로움이자 안전장치다.

### 3. source를 git으로 공유한다

적용 결과가 정상이라면 source 저장소에서 변경을 커밋하고 원격에 push한다. Git 작업 자체는 일반 저장소와 같다.

```sh
chezmoi cd
git add dot_gitconfig.tmpl
git commit -m "Configure Git identity by machine"
git push
exit
```

이때 공유하는 것은 회사 머신에서 렌더된 `~/.gitconfig`가 아니라 분기 의도를 보존한 source다. 그래서 같은 커밋으로도 머신마다 다른 destination을 재현할 수 있다.

## destination을 직접 고치면 왜 덮이는가

급해서 `~/.gitconfig`를 직접 수정했다고 하자. 당장은 Git이 새 값을 읽으므로 문제가 해결된 것처럼 보인다. 하지만 source와 target은 그대로이고 destination만 달라진 상태다.

```text
source:      기존 email을 만드는 템플릿
target:      기존 email
destination: 방금 손으로 바꾼 email
```

다음 `chezmoi apply`는 source로 target을 다시 계산한 뒤 destination을 target에 맞추려 한다. 다만 마지막 적용 이후 destination이 외부에서 수정되었으면, 기본적으로 덮어쓸지 사용자에게 확인한다. 직접 수정분을 source와 자동 병합하지는 않는다. 템플릿의 어느 조건을 고쳐야 하는지, 단순히 이 머신만의 임시 변경인지 알 수 없기 때문이다.

직접 수정한 내용을 살려야 한다면 우선 변경분을 따로 확인한 뒤 source에 의도적으로 반영한다. 템플릿 파일이라면 destination을 통째로 다시 가져오기보다 `chezmoi edit ~/.gitconfig`으로 조건과 원본 구조를 고치는 편이 안전하다. 렌더된 결과를 source에 덮어쓰면 머신 분기 자체를 잃을 수 있다.

## 변경을 어떻게 구분하는가 — 마지막 적용 기록과 status

앞의 세 상태만으로는 지금 target과 destination이 다른 이유를 구분하기 어렵다. source가 변경된 것인지, 프로그램이 destination을 직접 수정한 것인지 판단하려면 비교 기준이 하나 더 필요하다.

chezmoi는 마지막으로 자신이 기록한 상태(Last Written State)를 로컬의 영속 상태에 보관한다. 별도의 설정 원본이나 Git 커밋을 의미하지 않으며, 외부에서 destination이 변경되었는지 판단할 때 사용하는 기준이다.

```text
Source State + 머신별 데이터
      │
      └─ 계산 ────────────────────────────────┐
                                               ↓
Last Written State     Destination State     Target State
마지막 기록             현재 홈 파일          원하는 상태
       │                       │                  │
       └──── 첫째 칸 비교 ──────┘                  │
                               └── 둘째 칸 비교 ──┘

                               ←── apply ─────────┘
```

`chezmoi status`의 두 칸은 서로 다른 질문에 답한다.

- 첫째 칸: 마지막 기록과 비교해 현재 홈 파일이 달라졌는가?
- 둘째 칸: 현재 홈 파일을 원하는 상태로 맞추려면 어떤 변경이 필요한가?

이미 관리하는 일반 파일의 수정 사례를 기준으로 비교하면 다음과 같다. `·`은 실제 출력에서의 공백을 표현한다.

| 상태 | 마지막 기록 / 현재 홈 / 목표 | 해석 |
|---|---|---|
| `··` | A / A / A | 변경 없음(보통 출력되지 않음) |
| `·M` | A / A / B | 홈은 그대로이고 적용할 변경이 있음 |
| `M·` | A / B / B | 홈은 변경됐지만 이미 목표와 일치 |
| `MM` | A / B / A 또는 C | 홈도 변경됐고 적용할 내용도 다름 |

`MM`이라고 해서 source가 변경되지 않았다고 단정할 수는 없다. target이 A일 수도 있고 C일 수도 있다. `status`는 두 비교의 결과를 압축해서 보여주는 것이지 변경 원인이나 사용자의 의도까지 판단하지 않는다. 파일의 추가·삭제 및 스크립트 실행 상태는 [공식 status 명세](https://www.chezmoi.io/reference/commands/status/)를 참고한다.

### Neovim lockfile — apply와 re-add의 방향

Neovim의 `lazy-lock.json`을 심볼릭 링크가 아닌 일반 파일로 관리한다고 가정하자. lazy.nvim이 플러그인을 업데이트하면서 실제 홈의 lockfile을 A에서 B로 바꿔도 chezmoi source는 A로 남는다.

```text
Source State          Destination State
lazy-lock.json (A)    lazy-lock.json (B)
      │                       ↑
      │                  :Lazy update
      │                       │
      ├────── apply ─────────→│  원본 A를 배포
      │                       │
      │←───── re-add ─────────┤  실제 파일 B를 원본에 반영
```

마지막 적용 기록도 A라면 이 경우 `status`의 두 칸은 모두 `M`이다.

```sh
chezmoi status
# MM .config/nvim/lazy-lock.json
chezmoi diff ~/.config/nvim/lazy-lock.json
```

`diff`는 현재 홈에서 target으로 바뀔 내용을 보여준다. 홈에서 발생한 변경을 보존하려면 이를 확인한 뒤 해당 파일만 다시 가져온다.

```sh
chezmoi re-add ~/.config/nvim/lazy-lock.json
```

`re-add`는 이미 관리 중인 변경된 일반 파일을 source에 다시 반영하며 템플릿을 덮어쓰지 않는다. 대상 없이 실행하면 여러 변경 파일이 함께 들어올 수 있으므로 필요한 경로를 지정하는 편이 안전하다. 원본에 반영한 후에는 Git diff를 검토하고 커밋한다.

```text
status: 차이가 있는 위치 확인
   ↓
diff: 적용하면 바뀔 내용 확인
   ↓
변경 의도 판단
   ├─ 원본 기준으로 되돌린다 → apply
   ├─ 실제 파일 변경을 보존한다 → re-add (일반 파일)
   └─ 양쪽 변경을 조정한다 → source 편집 또는 merge
```

source와 destination을 분리해 관리하면 이처럼 적용 전 변경을 검토하고 외부 수정을 감지할 수 있다. 디렉터리 전체를 심볼릭 링크로 연결하면 내부 파일의 변경은 링크 대상인 원본에 직접 반영되므로, chezmoi가 각 내부 파일을 별도로 관리하는 방식과는 다르다. 심볼릭 링크가 편리한 경우와 일반 파일 관리의 장점은 [chezmoi vs 심링크](./2026-07-08-chezmoi-vs-symlink-dotfiles.md)에서 비교한다.

공식 자료: [Concepts](https://www.chezmoi.io/reference/concepts/), [apply](https://www.chezmoi.io/reference/commands/apply/), [re-add](https://www.chezmoi.io/reference/commands/re-add/), [외부 변경과 merge](https://www.chezmoi.io/user-guide/frequently-asked-questions/usage/).

## 핵심 한 방 — init --apply

두 번째 머신에서는 저장소를 내려받고 그 머신의 target을 계산한 뒤 destination에 적용한다.

```sh
chezmoi init --apply <repo>
```

첫 머신에서 source에 `work-laptop` 조건을 넣었더라도, 새 머신의 hostname이 다르면 개인 email이 들어간 target이 만들어진다. apply가 그 결과를 `~/.gitconfig`에 쓴다. 저장소의 동일한 source가 각 머신의 destination으로 변환되는 전체 흐름이 여기서 닫힌다.

이미 사용 중인 홈 파일을 바꿀 수 있으므로, 낯선 저장소라면 바로 `--apply`하지 말고 source를 먼저 검토해야 한다. 자신의 저장소이고 적용 결과를 알고 있을 때 초기 설정을 한 번에 줄여 주는 명령으로 보는 편이 정확하다.

## 정리

- source state는 git으로 추적하는 원본이고, target state는 source에서 계산한 이 머신의 기대 상태이며, destination state는 홈에 실제로 놓인 파일이다.
- 평소 흐름은 **source 편집 → `diff`로 target과 destination 비교 → `apply`로 destination 갱신**이다.
- destination 직접 편집은 source를 바꾸지 않는다. 마지막 적용 기록을 기준으로 외부 변경을 감지하고, `status`와 `diff`로 확인한 뒤 `apply` 또는 `re-add`의 방향을 결정한다.
- 템플릿을 source에 보존하면 같은 저장소로 머신마다 다른 destination을 재현할 수 있다.

전체 명령과 속성, 시크릿, 자동화 스크립트, 삭제 절차가 필요할 때는 [devkit chezmoi Cheatsheet](https://github.com/clang-engineer/devkit/blob/main/reference/cheatsheets/chezmoi.md)를 기준으로 확인하자.
