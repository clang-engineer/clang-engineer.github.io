---
title       : "개발자를 위한 크롬 확장 — 언제 설치할 가치가 있을까?"
description : "Vimium, Refined GitHub, Octotree, Floccus, SingleFile, Requestly를 Chrome과 GitHub 기본 기능, 권한, 사용 사례로 비교한다."
date        : 2026-12-16 00:00:00 +0900
updated     : 2026-12-17 00:00:00 +0900
categories  : [reference, "도구 평가"]
tags        : [chrome, browser-extension, tool-selection, floccus, bookmark, github, git, cli, synchronization]
pin         : false
hidden      : false
redirect_from:
  - /posts/reference/tools/2026-12-16-floccus-git-bookmark-sync/
---

코드는 로컬 편집기에서 읽고 GitHub에서는 PR(Pull Request)과 이슈만 확인한다면, 브라우저에 파일 탐색기를 하나 더 둘 이유는 적다. 반대로 여러 PC에서 브라우저 북마크를 공유하면서 Git 이력까지 남기려면 Chrome 기본 동기화와는 다른 도구가 필요하다. 확장을 고를 때는 **기본 기능으로 해결되지 않는 반복 작업이 있는지, 그 편의에 필요한 권한을 줄 만한지**부터 본다.

## 한눈에 보는 비교

2026-12-17 조회 기준이다. Stars는 연결된 GitHub 저장소의 누적 수, 사용자 수는 Chrome 웹 스토어의 반올림 표기다. 둘은 다른 지표이며, 설치 여부나 보안성을 판단하는 점수로 합산하지 않는다. 자세한 해석은 [오픈소스 도구 평가 기준](2026-11-16-open-source-tool-evaluation-signals.md)을 참고한다.

| 확장 | 설치를 검토할 때 | GitHub Stars | Chrome 웹 스토어 사용자 |
| --- | --- | ---: | ---: |
| Vimium | 페이지 안에서 링크를 마우스 없이 열고 싶을 때 | [27,172](https://github.com/philc/vimium) | [500K](https://chromewebstore.google.com/detail/dbepggeogbaibhgnhhndojpepiihcmeb) |
| Refined GitHub | PR 리뷰와 이슈 탐색에서 자잘한 불편이 반복될 때 | [32,646](https://github.com/refined-github/refined-github) | [100K](https://chromewebstore.google.com/detail/hlepfoohegkhhmjieoechaddaejaokhf) |
| Octotree | 클론하지 않고 저장소의 여러 파일을 자주 오갈 때 | [23,344 (구버전 저장소)](https://github.com/ovity/octotree) | [200K](https://chromewebstore.google.com/detail/bkhaagjahfmjljalopjnoealnfndnagc) |
| Floccus | 여러 기기의 북마크를 공유하고 Git 이력도 남기고 싶을 때 | [8,823](https://github.com/floccusaddon/floccus) | [80K](https://chromewebstore.google.com/detail/fnaicdffflnofjppbagibeoednhnbjhg) |
| SingleFile | 링크가 사라져도 웹페이지 사본을 열고 싶을 때 | [23,178](https://github.com/gildas-lormeau/SingleFile) | [600K](https://chromewebstore.google.com/detail/mpiodijhokgodhhofbcjdecpffjipkle) |
| Requestly | 개발 환경에서 요청 변경이나 응답 모킹을 반복할 때 | [123 (HTTP Interceptor)](https://github.com/requestly/interceptor) | [300K](https://chromewebstore.google.com/detail/mdnleldcmiljblolnjhpnblkcekpdkpa) |

Octotree의 공개 저장소는 현재 배포판이 아니라 과거 제한판의 소스다. Requestly는 제품군 중 HTTP Interceptor 저장소만 집계했다. 따라서 두 수치 모두 스토어 배포판의 사용자 수와 같은 대상을 집계한다고 볼 수 없다. 아래에서는 Floccus의 초기 설정 경험과 나머지 확장의 검토 판단을 구분한다.

## 키보드 탐색: Vimium

주소창 포커스나 탭 전환이 목적이라면 [Chrome 기본 단축키](https://github.com/clang-engineer/devkit/blob/main/reference/cheatsheets/chrome.md)부터 써보면 된다. Vimium은 페이지 **안의** 탐색까지 키보드로 옮기고 싶을 때 차이가 난다. 예를 들어 `f`를 누르면 링크에 표시된 키로 마우스 없이 원하는 링크를 열 수 있다. 실제로 자주 보는 문서에서 링크를 따라가는 일이 줄곧 불편할 때 설치할 만하다.

## GitHub 탐색과 리뷰: Refined GitHub와 Octotree

[GitHub 기본 파일 탐색](https://docs.github.com/en/repositories/working-with-files/using-files/navigating-code-on-github)으로 필요한 파일을 찾을 수 있다면 확장 없이 시작하는 편이 낫다. 두 후보는 기본 탐색에서 해결되지 않는 문제가 다르다.

- **Refined GitHub**는 GitHub 화면을 전반적으로 다듬는다. 예를 들어 PR 파일 트리에서 이미 본 파일을 흐리게 표시해 남은 파일을 찾기 쉽게 한다. 이슈 본문의 이슈 참조를 링크로 바꾸는 등 PR 밖에도 적용된다.
- **Octotree**는 사이드바의 저장소 파일 트리에 집중한다. PR 여부와 상관없이, 클론하지 않은 저장소에서 여러 폴더를 펼치고 파일을 오가는 일이 잦을 때 기본 트리와 비교할 만하다.

Refined GitHub를 검토할 때는 **브라우저 사이트 권한과 GitHub 토큰 권한을 따로** 봐야 한다. [확장 권한 선언](https://github.com/refined-github/refined-github/blob/main/source/manifest.json)에 따라 GitHub 페이지에 접근하므로, 토큰을 추가하지 않아도 로그인한 상태에서 연 비공개 페이지의 내용에 접근할 수 있다. 반면 PAT(Personal Access Token, GitHub API에 인증하는 개인 토큰)는 별도 설정이다. [확장 설정](https://github.com/refined-github/refined-github/blob/main/source/options/options.svelte)은 토큰 없는 사용을 공식 지원하지 않는다고 안내하며, 기본 생성 링크에서 `repo`, `read:project`, `workflow` 범위를 요청한다. 회사 계정으로 설치하거나 토큰을 발급하기 전에는 조직의 확장·PAT 정책을 확인한다. 비공개 PR을 가끔 확인하는 정도라면 기본 GitHub 화면으로 충분하다.

## 링크와 페이지 보존: Floccus와 SingleFile

Floccus는 **다시 찾아갈 URL을 동기화**하고, SingleFile은 **현재 웹페이지를 하나의 HTML 파일로 보존**한다. 링크만 여러 기기에서 공유할 목적이라면 페이지를 복제할 필요는 없다. 반대로 사라질 수 있는 문서의 사본이 필요하다면 북마크만으로는 부족하다. SingleFile로 저장한 사본은 오프라인에서 직접 열어 필요한 내용이 남았는지 확인한다. 로그인해서 본 페이지에는 개인정보나 업무 데이터가 포함될 수 있으므로 공유 폴더에 저장하기 전에 내용을 확인한다.

### Floccus + GitHub 초기 적용 사례

여러 PC에서 브라우저를 사용하다 보면 북마크를 저장하는 것보다 **필요한 링크를 다시 찾는 일**이 어려워진다. 북마크가 브라우저마다 흩어져 있거나 폴더 구조가 복잡하면 어느 기기에서 어디에 저장했는지 기억해야 한다.

문서와 개발 환경을 Git으로 관리하는 것처럼 북마크도 브라우저 밖에서 검색하고 수정할 수 있는 데이터로 관리하고 싶었다. 이를 위해 별도 서버를 운영하지 않고 GitHub를 동기화 저장소로 사용하는 [Floccus](https://github.com/floccusaddon/floccus)를 선택했다.

> 아래 Floccus 사례는 2026-12-16 기준의 도입 결정과 초기 설정 기록이다. 여러 기기에서의 장기 운영과 외부 편집의 충돌 처리까지 검증한 후기는 아니다.
{: .prompt-info }

#### 브라우저는 사용 인터페이스, Git은 공통 저장소

Floccus는 브라우저의 기본 북마크와 외부 저장소를 동기화하는 도구다. Git over HTTPS 방식을 선택하면 별도의 개인 서버 대신 GitHub에 북마크를 보관할 수 있다.

```text
개인 PC의 브라우저  ←→ Floccus ─┐
회사 PC의 브라우저  ←→ Floccus ─┼─ 동기화 ↔ GitHub (Private)
다른 PC의 브라우저  ←→ Floccus ─┘             └─ bookmarks.xbel
                                                     ↕ git pull / push
                                               로컬 Git 저장소
                                               (CLI / Editor / Agent)
```

각 브라우저의 북마크는 로컬에 남는다. 따라서 인터넷 연결이나 GitHub 접근이 일시적으로 불가능해도 이미 내려받은 북마크를 사용할 수 있다. 다만 기기 간 변경사항의 전파는 다시 연결해 동기화할 때 이루어진다.

Floccus는 동기화 시 변경된 북마크 파일을 커밋하므로 저장소에 변경 이력이 남는다. GitHub Actions나 항상 켜진 개인 PC, VPN을 별도로 구성할 필요는 없다. 단, 회사 네트워크에서 GitHub 접근이 허용되어 있어야 한다.

#### Karakeep 대신 Floccus를 선택한 이유

[Karakeep](https://github.com/karakeep-app/karakeep)은 링크뿐 아니라 노트·이미지를 수집하고, 본문 검색·자동 태깅·페이지 보존까지 제공하는 북마크 관리 서비스다. 자체 서버에 설치할 수도 있고 [관리형 Cloud](https://docs.karakeep.app/installation/cloud-hosting/)를 사용할 수도 있다.

두 도구는 북마크를 다루지만 해결하는 문제가 다르다.

| 비교축 | Floccus + Git | Karakeep |
| --- | --- | --- |
| 우선 목적 | 기존 브라우저 북마크 공유 | 자료 수집·검색·보존 |
| 저장 원본 | Git 저장소의 북마크 파일 | 애플리케이션이 관리하는 데이터 |
| 탐색 | 브라우저, 로컬 파일, CLI | 전용 UI, 본문 검색, CLI/API |
| 자동 분류 | 외부 도구로 확장 | AI 기반 태깅 지원 |
| 운영 | Git 호스팅과 확장 프로그램 | 직접 호스팅 또는 관리형 서비스 |

업무 중 자주 접근하는 URL을 여러 PC에서 바로 찾아 쓰고, 기존 브라우저 북마크와 CLI 중심 환경을 유지하려는 상황에서는 Floccus가 더 단순한 선택이다. 반면 읽을거리의 본문까지 검색하거나 링크가 사라져도 내용을 보존해야 한다면 Karakeep의 역할이 커진다.

#### GitHub 연결에서 확인한 인증 문제

초기 동기화에서는 다음과 같이 Git push 단계에서 오류가 발생했다.

```text
(git) fetch from remote
(git) checkout branch main
(git) commit
(git) push
Syncing failed with HTTP Error: 401
```

fetch 이후 push에서 실패했으므로 우선 GitHub 인증정보와 쓰기 권한을 확인해야 한다. GitHub 계정 비밀번호 대신 Personal Access Token(PAT)을 사용한다.

[Fine-grained PAT 생성](https://github.com/settings/personal-access-tokens/new)에서 북마크 전용 저장소만 선택하고 `Contents: Read and write` 권한을 부여한다. Metadata 읽기 권한은 기본으로 추가된다. 다른 저장소나 Actions에 대한 권한은 필요하지 않다.

Floccus에서는 Git over HTTPS 프로필을 생성하고 다음 정보로 연결한다. URL은 예시다.

| 항목 | 설정 |
| --- | --- |
| Repository URL | `https://github.com/OWNER/bookmarks.git` |
| Username | GitHub 사용자명 |
| Password | 발급받은 PAT |
| Branch | `main` |
| Bookmark file | `bookmarks.xbel` |
| File format | XBEL (XML 기반 북마크 형식) |

기존 브라우저에서 북마크 HTML을 백업한 뒤, 동기화할 로컬 폴더를 지정하고 첫 동기화를 실행한다. 저장소에 북마크 파일과 커밋이 생겼는지 확인한 다음 다른 기기를 연결한다. 기존 북마크를 유지할 기기에서는 처음부터 덮어쓰기 방향을 선택하지 않는다.

평상시에는 양방향 동기화를 사용하고 시작 시·변경 시·주기적 동기화를 활성화하는 구성을 우선 검토한다. 같은 폴더에 Chrome Sync 등 다른 동기화 기능을 동시에 적용하면 중복이 발생할 수 있어 브라우저 자체의 북마크 동기화는 끈다.

#### Sync, Push up once, Pull down once의 차이

Floccus의 일반 동기화와 위·아래 화살표는 변경사항을 처리하는 기준이 다르다. 기본 전략인 Merge에서는 여러 기기의 추가·수정·이동·삭제를 병합한다.

| 동작 | 방향 | 결과 |
| --- | --- | --- |
| Sync (Merge 전략) | Chrome ↔ GitHub | 양쪽 변경사항 병합 |
| Push up once (↑) | Chrome → GitHub | 현재 브라우저의 북마크를 기준으로 원격 북마크 교체 |
| Pull down once (↓) | GitHub → Chrome | 원격 북마크를 기준으로 현재 브라우저의 북마크 교체 |

위·아래 화살표는 단순히 새 북마크를 추가하는 기능이 아니라 한쪽 상태를 기준으로 다른 쪽을 덮어쓰는 일회성 동작이다. 대상에만 있는 북마크가 삭제될 수 있다. 이는 프로필의 기본 동기화 전략을 영구적으로 변경하는 것과도 다르다.

평소에는 Merge 전략으로 Sync를 사용하고, 여러 기기의 변경사항을 유지할 필요가 없는 상황에서만 Push up once 또는 Pull down once를 선택한다. 상세 동작은 [Floccus 공식 가이드](https://floccus.org/guides/)의 동기화 전략을 참조한다.

#### Git 저장소를 활용한 검색과 정리

북마크가 Git 저장소의 텍스트 파일에 있다는 점이 중요하다. 브라우저 UI를 열지 않고도 로컬에 내려받은 파일에서 제목이나 URL을 검색할 수 있다.

```bash
git pull --ff-only
rg -i 'postgres|kubernetes' bookmarks.xbel
git log --oneline -- bookmarks.xbel
```

탐색을 확장하려면 XML 파서로 제목·URL·폴더를 추출해 fzf에 후보로 전달할 수 있다. 단순 문자열 검색과 달리 구조화된 파싱은 XML Entity와 폴더 경계를 처리할 수 있다. 아직 별도 북마크 선택기는 구현하지 않았다.

AI Agent에게도 같은 파일을 제공하면 제목 개선, 중복 URL 후보 찾기, 폴더 분류안 생성 등을 요청할 수 있다. 다만 Agent가 제안하는 정리와 실제 저장소에 반영하는 작업은 구분한다.

##### 외부 편집은 검증 후 동기화한다

GitHub 웹 또는 로컬 편집기로 XBEL 파일을 수정하는 방식도 가능하지만, Floccus가 관리하는 ID와 XML 구조를 유지해야 한다. 수동 편집이 양방향 동기화에서 어떻게 병합되는지는 변경 유형과 기존 동기화 상태에 따라 달라질 수 있다.

대량 정리를 하기 전에는 다음 절차를 권장한다.

1. 모든 기기의 변경사항을 먼저 동기화하고 자동 동기화를 일시 중지한다.
2. 최신 커밋을 내려받아 소규모 변경부터 시험한다.
3. XML 유효성, 변경된 제목·URL·폴더, 기존 ID 보존 여부를 확인하고 Git diff를 검토한다.
4. 변경을 커밋하고 push한 뒤 한 기기에서 수동 동기화하여 실제 결과를 확인한다.
5. 문제가 없으면 다른 기기에 동기화를 재개한다.

Git 이력은 복구 수단이지만, 과거 커밋을 복원했다고 해서 각 브라우저의 상태도 자동으로 원하는 시점으로 되돌아간다고 단정할 수 없다. 복구 시에는 동기화 방향까지 확인해야 한다.

#### 보안과 재검토 조건

GitHub Private 저장소는 공개 접근을 제한하지만 Floccus의 Git 방식에는 종단 간 암호화가 제공되지 않는다. URL의 쿼리 문자열에 토큰이 포함될 수도 있고, 내부 서비스 주소나 제목 자체가 민감한 정보일 수 있다.

- PAT는 북마크 저장소에만 권한을 부여하고 만료·갱신을 관리한다.
- PAT와 인증정보는 북마크 파일이나 블로그에 기록하지 않는다.
- 업무용 URL의 외부 저장은 조직의 보안 정책을 먼저 확인한다.
- AI Agent에 파일을 전달하기 전 민감한 URL의 포함 여부와 외부 전송 범위를 확인한다.

개인 정보 관리에서 북마크의 역할은 다시 접근할 URL을 보관하는 것이다. 프로젝트 문서나 인증정보까지 북마크 저장소에 합칠 필요는 없다.

우선 Floccus로 여러 PC의 북마크를 한곳에 모으고, 기존 브라우저와 CLI에서 링크를 쉽게 찾을 수 있는지 확인한다. 이후 본문 검색·자료 보존·자동 태깅에 대한 요구가 커진다면 Karakeep과 같은 전용 관리 서비스를 다시 검토할 수 있다.

## HTTP 디버깅: Requestly

요청과 응답을 관찰하거나 한 페이지의 응답을 임시로 바꾸는 정도라면 Chrome DevTools의 Network 탭과 [Local Overrides](https://developer.chrome.com/docs/devtools/overrides/)를 먼저 써볼 수 있다. Requestly는 개발 중 같은 요청 변경이나 모킹 규칙을 반복해서 적용할 때 검토할 후보로, 예를 들어 개발 환경에서 API가 빈 결과를 돌려줄 때 화면이 어떻게 보이는지 확인하는 데 쓸 수 있다. 요청을 수정하는 규칙은 개발 호스트로 한정하고, 업무 브라우저에서는 설치 전에 사이트 접근 권한과 조직 정책을 확인한다.

## 참고 자료

- [Floccus 공식 사용 가이드 — Git 동기화 및 동기화 전략](https://floccus.org/guides/)
- [Floccus FAQ](https://floccus.org/faq/)
- [GitHub Personal Access Token 관리](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)
- [Karakeep 공식 저장소](https://github.com/karakeep-app/karakeep)
