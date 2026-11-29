---
title       : "fzf로 2단계 선택기 만들기 — Tinty 테마 목록과 Backspace 되돌아가기"
description : "Tinty 테마 선택기를 사례로 후보 행의 표시와 반환값을 분리하고, Fish 반복문과 fzf 키 액션으로 2단계 탐색과 되돌아가기를 구현한다."
date        : 2026-11-29 00:00:00 +0900
categories  : [reference, "도구 평가"]
tags        : [fzf, fish, tinty, picker, guide]
pin         : false
hidden      : false
---

`tinty apply`에 넣을 테마를 고를 때 평면 목록에서는 같은 테마의 변형이 흩어져 보였다. 먼저 테마 계열(family)을 고르고 그 안에서 변형(variant)을 고르면 탐색하기 쉽다. 문제는 두 번째 화면에서 첫 번째 화면으로 돌아가고, 검색 중인 Backspace는 평소처럼 동작하게 만드는 것이었다.

해법은 **fzf에 여러 페이지를 만드는 것이 아니라 Fish가 fzf를 두 번 실행하는 것**이다. fzf는 한 화면의 후보 검색·표시·키 액션을 맡고, Fish는 단계와 선택 결과를 관리한다. [fzf 로드맵](../../shell/2026-11-24-00-fzf-roadmap.md)의 후보 공급자 → 선택 UI → 결과 소비자 구분을 실제 선택기에 적용한 사례다. 일반적인 옵션 목록은 [fzf 치트시트](https://github.com/clang-engineer/devkit/blob/main/reference/cheatsheets/fzf.md)를 참고하면 된다.

## 먼저 목록 한 개를 고른다

다음 명령은 Fish 셸에서 실행한다.

```fish
function pick_fruit
    set -l choice (printf '%s\n' apple banana cherry | fzf --prompt='Fruit> ')
    or return
    printf '선택: %s\n' "$choice"
end
pick_fruit
```

파이프의 각 줄이 후보가 된다. Enter를 누르면 fzf가 선택한 줄을 표준출력으로 내보내고, Fish의 명령 치환 `(...)`이 그 결과를 받는다. 취소하면 fzf가 실패 상태를 반환하므로 `or return`으로 함수를 끝낼 수 있다.

## 표시 문구와 실제 ID를 분리한다

Tinty에서는 사람에게 보여줄 이름과 명령에 넣을 scheme ID가 다르다. 탭으로 구분된 행을 만들어 fzf에는 네 번째 필드만 표시할 수 있다.

```fish
printf 'V\tbase16-ocean\tocean\t16  dark\nV\tbase24-ocean\tocean\t24  light\n' \
    | fzf --delimiter '\t' --with-nth 4 --no-sort \
        --preview 'printf "Scheme ID: %s\n" {2}'
```

화면에는 `16  dark`, `24  light`만 보인다. `--with-nth 4`는 **표시를 바꾸는 옵션**이며, 선택 결과는 원래의 탭 구분 행이다. `{2}`는 원본 행의 두 번째 필드를 미리보기에 전달한다. `--no-sort`는 미리 정한 후보 순서를 유지한다. 실제 Tinty 선택기는 `tinty list`와 메타데이터로 family 행(`F`)·variant 행(`V`)을 생성하고, family를 먼저 정렬한 뒤 fzf에 공급한다. fzf가 가족 관계나 인기 순위를 계산하는 것은 아니다.

## 두 화면과 되돌아가기를 Fish에서 연결한다

아래 함수는 Tinty 없이도 실습할 수 있는 축소판이다. Fish 셸에 붙여 넣고 `demo_picker`를 호출한다.

```fish
function demo_picker
    set -l families fruit drink

    while true
        set -l family (printf '%s\n' $families | fzf --prompt='Family> ')
        or return

        switch $family
            case fruit
                set -l items apple banana
            case drink
                set -l items coffee tea
        end

        set -l choice (printf '%s\n' $items | fzf \
            --prompt='Item> ' \
            --header='빈 검색창에서 Backspace: 이전 목록' \
            --bind 'backspace:transform:if [ -z "$FZF_QUERY" ]; then echo "print(__back__)+accept"; else echo backward-delete-char; fi')
        or return

        if test "$choice" = __back__
            continue
        end

        printf '선택: %s / %s\n' "$family" "$choice"
        return
    end
end

demo_picker
```

첫 번째 fzf가 family를 반환하면 Fish가 해당 항목만 두 번째 fzf에 공급한다. 두 번째 화면에서 `Esc`를 누르면 종료한다. 검색창에 글자가 있을 때 Backspace는 `backward-delete-char`로 글자만 지운다. 검색창이 비었을 때는 `transform` 명령이 `print(__back__)+accept`라는 **fzf 액션 문자열**을 출력한다. fzf는 `__back__`을 선택 결과로 출력하고 종료하며, Fish는 이 신호를 받아 `continue`로 첫 화면을 다시 연다. `FZF_QUERY`는 fzf가 액션 명령에 제공하는 현재 검색어다. `__back__`은 실제 후보와 겹치지 않도록 정한 제어용 값이다.

여기서 `transform`의 출력은 후보 목록이 아니라 **실행할 액션 이름**이다. 반면 `print(...)`의 출력은 fzf가 종료할 때 Fish가 받는 **선택 결과**다. 이 두 출력 경로를 구별하면 되돌아가기 동작을 이해하기 쉽다.

## 실제 명령줄에는 선택한 ID만 넣는다

Tinty 선택기에서는 family 선택 직후 두 번째 fzf에 해당 family의 `V` 행만 전달한다. 선택 결과를 탭으로 나눠 ID를 꺼낸다.

```fish
set -l fields (string split \t -- "$selection")
set -l id "$fields[2]"
commandline --current-token --replace -- "$id"
```

이를 `fish_user_key_bindings`의 Shift-Tab에 연결하되, 현재 입력이 `tinty apply …`가 아니면 Fish의 기본 `complete-and-search`로 돌린다. `tinty info`는 기존 자동완성을 그대로 쓴다. 선택기는 **테마를 즉시 적용하지 않고** 입력 중인 인자만 채우므로, 사용자가 명령을 확인한 후 Enter로 실행한다.

실제 구현은 [Fish 위젯](https://github.com/clang-engineer/dotfiles/blob/main/chezmoi/dot_config/fish/functions/__tinty_scheme_widget.fish)과 [후보 생성 함수](https://github.com/clang-engineer/dotfiles/blob/main/chezmoi/dot_config/fish/functions/__tinty_ranked_schemes.fish)로 나뉜다. 실제 위젯은 두 화면의 미리보기, 현재 테마 라벨, 돌아올 때 이전 family 위치를 맞추는 `load:pos(...)`도 추가한다. 핵심 구조는 위 예제 그대로다. **후보의 의미와 단계 전환은 셸, 현재 후보의 탐색과 상호작용은 fzf**가 담당한다.

## 참고 자료

- [fzf 매뉴얼 — 필드 표시, 미리보기, 키 바인딩과 액션](https://man.archlinux.org/man/fzf.1.en)
- [Fish 문서 — 명령 치환과 함수](https://fishshell.com/docs/current/language.html)
