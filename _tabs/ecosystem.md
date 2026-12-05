---
layout: page
icon: fas fa-chart-bar
order: 4
title: Rankings
permalink: /rankings/
hidden: true
navigation: radar
page_class: radar-page rankings-page
redirect_from:
  - /ecosystem/
---

개발 도구와 플러그인을 분야별로 발견하고, **GitHub Stars 변화**를 비교합니다.

<ecosystem-rankings default-period="0" src="{{ '/data/rankings.json' | relative_url }}?v=20261125-plugin-framework-coverage"></ecosystem-rankings>

<script type="module" src="https://cdn.jsdelivr.net/gh/clang-engineer/ecosystem-rankings@5ff25c37f74bc2bebcc184d839dcced29dfd1bc0/viewer/element.js?v=20261123-ranking-skeleton"></script>

<dialog id="ranking-category-dialog" aria-labelledby="ranking-category-heading">
  <form method="dialog" class="ranking-picker-header">
    <h2 id="ranking-category-heading">랭킹 분야</h2>
    <button type="submit" aria-label="닫기" autofocus>×</button>
  </form>
  <div class="ranking-picker-groups"></div>
</dialog>

<script type="module">
  const rankings = document.querySelector('ecosystem-rankings');
  const dialog = document.querySelector('#ranking-category-dialog');
  const groups = dialog.querySelector('.ranking-picker-groups');

  if (rankings && typeof dialog.showModal === 'function') {
    const categoriesByDomain = {
      "domain:terminal": [
        "terminal-emulators",
        "terminal-multiplexers",
        "tmux-plugins",
        "shell-environments",
        "shell-plugins",
        "fish-plugins",
        "zsh-plugins",
        "shell-prompts",
        "cli-help"
      ],
      "domain:files": [
        "cli-search-tools",
        "fzf-ecosystem",
        "terminal-file-managers",
        "yazi-plugins",
        "cli-file-text-utilities",
        "cli-data-processing"
      ],
      "domain:editor": [
        "terminal-editors",
        "neovim-plugins"
      ],
      "domain:vcs": [
        "git-tui"
      ],
      "domain:database": [
        "cli-database-clients"
      ],
      "domain:operations": [
        "terminal-system-monitors",
        "log-viewers",
        "cli-http-api-clients",
        "secret-management"
      ],
      "domain:environment": [
        "package-managers",
        "dotfiles-managers",
        "window-managers",
        "developer-color-themes",
        "terminal-effects"
      ],
      "domain:development": [
        "development-environment-managers",
        "task-runners",
        "cli-benchmarking",
        "browser-automation",
        "ai-coding-agents"
      ]
    };
    const domains = {{ site.data.tool_domains | jsonify }};
    const layout = domains.map(({id, name}) => [name, categoriesByDomain[id] ?? []]);
    const categoryLabels = new Map([['shell-plugins', 'Bash·Nushell 확장'], ['fish-plugins', 'Fish 플러그인'], ['zsh-plugins', 'Zsh 플러그인'], ['cli-help', '명령어 예시·치트시트'], ['fzf-ecosystem', 'fzf 연동 도구']]);

    function addGroup(title, options, selected) {
      if (!options.length) return;
      const section = document.createElement('section');
      const heading = document.createElement('h3');
      heading.textContent = title;
      const list = document.createElement('div');
      list.className = 'ranking-picker-items';
      for (const option of options) {
        const button = document.createElement('button');
        button.type = 'button';
        button.dataset.rankingCategory = option.value;
        button.textContent = categoryLabels.get(option.value) ?? option.textContent;
        if (option.value === selected) {
          button.setAttribute('aria-current', 'true');
          button.setAttribute('autofocus', '');
        }
        list.append(button);
      }
      section.append(heading, list);
      groups.append(section);
    }

    function openPicker(select) {
      groups.replaceChildren();
      const remaining = new Map(Array.from(select.options, option => [option.value, option]));
      remaining.delete('declarative-system-managers');
      remaining.delete('theme-management');
      remaining.delete('container-tui');
      remaining.delete('ai-agent-ecosystem');
      remaining.delete('document-diagram-tools');
      for (const [title, ids] of layout) {
        const options = [];
        for (const id of ids) {
          if (remaining.has(id)) {
            options.push(remaining.get(id));
            remaining.delete(id);
          }
        }
        addGroup(title, options, select.value);
      }
      addGroup('기타 분야', [...remaining.values()], select.value);
      dialog.showModal();
      groups.querySelector('[aria-current="true"]')?.focus();
    }

    function enhanceSelect() {
      const select = rankings.querySelector('select[data-category]');
      if (!select || select.parentElement.nextElementSibling?.matches('.ranking-picker-trigger')) return;
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'ranking-picker-trigger';
      const current = document.createElement('span');
      current.textContent = categoryLabels.get(select.value) ?? select.selectedOptions[0]?.textContent ?? '분야 선택';
      const caption = document.createElement('span');
      caption.className = 'ranking-picker-caption';
      caption.textContent = '분야';
      button.append(caption, current);
      button.setAttribute('aria-haspopup', 'dialog');
      button.setAttribute('aria-controls', dialog.id);
      button.addEventListener('click', () => openPicker(select));
      const label = select.parentElement;
      label.insertAdjacentElement('afterend', button);
      select.hidden = true;
      label.hidden = true;
    }

    groups.addEventListener('click', event => {
      const button = event.target.closest('button[data-ranking-category]');
      const select = rankings.querySelector('select[data-category]');
      if (!button || !select) return;
      if (select.value !== button.dataset.rankingCategory) {
        select.value = button.dataset.rankingCategory;
        select.dispatchEvent(new Event('change', { bubbles: true }));
      }
      dialog.close();
    });

    dialog.addEventListener('close', () => {
      enhanceSelect();
      rankings.querySelector('.ranking-picker-trigger')?.focus();
    });

    new MutationObserver(enhanceSelect).observe(rankings, { childList: true, subtree: true });
    enhanceSelect();
  }
</script>

<style>
  ecosystem-rankings label[hidden] { display: none; }
  .ranking-picker-trigger,
  #ranking-category-dialog button {
    border: 1px solid var(--main-border-color, #888);
    border-radius: .6rem;
    background: var(--main-bg, Canvas);
    color: var(--text-color, CanvasText);
    cursor: pointer;
  }
  .ranking-picker-trigger {
    display: grid;
    grid-template-columns: auto minmax(0, 1fr) auto;
    align-items: center;
    gap: .55rem;
    min-width: 0;
    min-height: 2.5rem;
    padding: .35rem .7rem;
    font-size: .84rem;
    text-align: start;
  }
  .ranking-picker-trigger span:last-child {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    font-weight: 650;
  }
  .ranking-picker-caption { color: var(--text-muted-color, GrayText); }
  .ranking-picker-trigger::after {
    content: '';
    width: .45rem;
    height: .45rem;
    margin-block-start: -.2rem;
    border: solid currentColor;
    border-width: 0 1.5px 1.5px 0;
    transform: rotate(45deg);
  }
  #ranking-category-dialog {
    width: min(46rem, calc(100% - 2rem));
    max-height: 85vh;
    max-height: 85dvh;
    padding: 0;
    border: 1px solid var(--main-border-color, #888);
    border-radius: 1rem;
    background: var(--main-bg, Canvas);
    color: var(--text-color, CanvasText);
    box-shadow: 0 1.5rem 5rem rgb(0 0 0 / 28%);
    overscroll-behavior: contain;
  }
  #ranking-category-dialog::backdrop { background: rgb(12 18 30 / 58%); }
  .ranking-picker-header {
    position: sticky;
    top: 0;
    z-index: 1;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    padding: .85rem 1.2rem;
    background: var(--main-bg, Canvas);
    border-bottom: 1px solid var(--main-border-color, #888);
  }
  .ranking-picker-header h2 { margin: 0; font-size: 1.2rem; font-weight: 700; }
  #ranking-category-dialog .ranking-picker-header button {
    width: 2.5rem;
    height: 2.5rem;
    padding: 0;
    font-size: 1.5rem;
    line-height: 1;
  }
  .ranking-picker-groups {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: .75rem;
    padding: 1rem 1.2rem 1.2rem;
  }
  .ranking-picker-groups section {
    padding: .75rem;
    border: 1px solid var(--main-border-color, #888);
    border-radius: .75rem;
    background: var(--card-bg, var(--main-bg, Canvas));
  }
  .ranking-picker-groups h3 {
    margin: 0 0 .4rem;
    padding-inline-start: .45rem;
    color: var(--text-muted-color, GrayText);
    font-size: .85rem;
    font-weight: 700;
  }
  .ranking-picker-items { display: grid; gap: .15rem; }
  #ranking-category-dialog .ranking-picker-items button {
    display: grid;
    grid-template-columns: minmax(0, 1fr) auto;
    align-items: center;
    gap: .5rem;
    min-height: 2.75rem;
    padding: .4rem .5rem;
    border-color: transparent;
    background: transparent;
    font-size: .92rem;
    text-align: start;
    overflow-wrap: anywhere;
  }
  .ranking-picker-trigger:hover,
  #ranking-category-dialog button:hover { border-color: var(--link-color, #448aff); }
  #ranking-category-dialog .ranking-picker-items button:hover,
  #ranking-category-dialog .ranking-picker-items button[aria-current="true"] {
    border-color: var(--link-color, #448aff);
    background: color-mix(in srgb, var(--link-color, #448aff) 9%, transparent);
  }
  #ranking-category-dialog button[aria-current="true"] { font-weight: 700; }
  #ranking-category-dialog button[aria-current="true"]::after {
    content: '';
    width: .48rem;
    height: .8rem;
    margin-inline-end: .17rem;
    border: solid var(--link-color, #448aff);
    border-width: 0 2px 2px 0;
    transform: rotate(45deg);
  }
  .ranking-picker-trigger:focus-visible,
  #ranking-category-dialog button:focus-visible {
    outline: 2px solid var(--link-color, #448aff);
    outline-offset: 2px;
  }
  @media (max-width: 640px) {
    .ranking-picker-groups { grid-template-columns: 1fr; padding: .75rem; }
    .ranking-picker-header { padding: .6rem .85rem; }
  }

  /* Match both filters inside the viewer, including after it renders again. */
  .rankings-page ecosystem-rankings .er-toolbar {
    padding: .85rem 1rem;
    gap: .75rem 1rem;
    background: var(--card-bg, var(--main-bg, Canvas));
  }
  .rankings-page ecosystem-rankings .er-toolbar > div:first-child:has(.er-heading) { display: none; }
  .rankings-page ecosystem-rankings .er-controls {
    display: grid;
    grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr);
    gap: .5rem;
    width: min(100%, 26rem);
  }
  .rankings-page ecosystem-rankings .er-controls .ranking-picker-trigger,
  .rankings-page ecosystem-rankings .er-controls label:has(select[data-period]) {
    box-sizing: border-box;
    width: 100%;
    min-width: 0;
    min-height: 2.75rem;
    padding: .35rem .65rem;
    border: 1px solid var(--er-border, var(--main-border-color, #888));
    border-radius: .6rem;
    background: var(--main-bg, Canvas);
    font-size: .84rem;
  }
  .rankings-page ecosystem-rankings .er-controls label:has(select[data-period]) {
    display: grid;
    grid-template-columns: auto minmax(0, 1fr);
    align-items: center;
    gap: .4rem;
    margin: 0;
    color: var(--text-muted-color, GrayText);
  }
  .rankings-page ecosystem-rankings .er-controls select[data-period] {
    width: 100%;
    min-width: 0;
    padding: .25rem 0;
    border: 0;
    background: transparent;
    color: var(--text-color, CanvasText);
    font-size: inherit;
    font-weight: 650;
    text-overflow: ellipsis;
    cursor: pointer;
  }
  .rankings-page ecosystem-rankings .er-controls .ranking-picker-trigger:hover,
  .rankings-page ecosystem-rankings .er-controls label:has(select[data-period]):hover {
    border-color: var(--link-color, #448aff);
  }
  .rankings-page ecosystem-rankings .er-controls label:has(select[data-period]:focus-visible) {
    outline: 2px solid var(--link-color, #448aff);
    outline-offset: 2px;
  }
  .rankings-page ecosystem-rankings .er-controls select[data-period]:focus-visible { outline: none; }
  .rankings-page ecosystem-rankings .er-meta {
    padding: .6rem 1rem;
    background: color-mix(in srgb, var(--text-color, CanvasText) 3%, var(--main-bg, Canvas));
  }
  .rankings-page ecosystem-rankings .er-item { padding-inline: 1rem; }
  .rankings-page ecosystem-rankings .er-item:focus-within {
    background: color-mix(in srgb, var(--link-color, #448aff) 5%, var(--main-bg, Canvas));
  }
  @media (hover: hover) {
    .rankings-page ecosystem-rankings .er-item:hover {
      background: color-mix(in srgb, var(--link-color, #448aff) 5%, var(--main-bg, Canvas));
    }
  }
  @media (max-width: 640px) {
    .rankings-page ecosystem-rankings .er-controls { width: 100%; }
    .rankings-page ecosystem-rankings .er-toolbar { gap: .6rem; }
  }
</style>

<details class="ecosystem-about">
  <summary>랭킹 안내</summary>
  <p>GitHub Topic과 저장소 이름·설명 검색으로 프로젝트를 자동 발견하고, 공식·커뮤니티 목록에서 확인한 주요 저장소를 명시적 포함 목록으로 보완합니다. 목록 자체를 자동 동기화하는 방식은 아닙니다.</p>
  <p>플러그인 분야에는 해당 도구의 플러그인 매니저·설정 프레임워크도 포함합니다. 예를 들어 Oh My Fish와 Fisher는 Fish Plugins에, Oh My Zsh와 Prezto는 Zsh Plugins에 함께 표시합니다. Topic이나 설명에 “plugin”이 없어 검색에서 빠지는 주요 저장소는 포함 목록으로 보강합니다. 그 외 셸에서는 Bash와 Nushell 확장을 비교합니다. 순위에 포함된다는 것이 현재 유지보수나 설치를 권장한다는 뜻은 아닙니다.</p>
  <p>기존 분야와 Zsh Plugins, Fish Plugins, Yazi Plugins, fzf Ecosystem을 하나의 분야 선택 목록에서 탐색합니다. 같은 저장소는 관련 분야에 중복 노출될 수 있으며, 모음 저장소 안의 개별 플러그인에는 별도의 Stars를 부여하지 않습니다.</p>
  <p>Developer Color Themes는 여러 개발 도구에서 쓰이는 컬러 테마 프로젝트를 선별해 비교합니다. Stars는 저장소 전체의 수치이며, Catppuccin Latte 같은 개별 색상 변형의 인기도를 뜻하지 않습니다.</p>
  <p>주간·월간 순위는 수집된 과거 Stars와 비교하며, 기록이 부족하면 전체 누적 순위를 임시로 보여줍니다. 수집 범위와 최소 Stars 기준은 분야별로 다릅니다.</p>
  <p>Stars는 관심도 지표로, 품질이나 실제 사용량을 의미하지 않습니다. 검색 특성상 일부 프로젝트가 누락되거나 관련 없는 저장소가 포함될 수 있습니다.</p>
  <p><a href="https://github.com/clang-engineer/clang-engineer.github.io/blob/main/ecosystems.yml">수집 분야 설정</a> · <a href="https://github.com/clang-engineer/ecosystem-rankings">수집기 소스</a></p>
</details>

<style>
  .ecosystem-about {
    margin-top: 1.25rem;
    padding: .8rem 1rem;
    border: 1px solid var(--main-border-color);
    border-radius: .65rem;
    color: var(--text-muted-color);
    font-size: .86rem;
  }
  .ecosystem-about summary {
    cursor: pointer;
    color: var(--text-color);
    font-weight: 600;
  }
  .ecosystem-about[open] summary { margin-bottom: .75rem; }
  .ecosystem-about p { margin: .5rem 0; line-height: 1.65; }
  .ecosystem-about p:last-child { margin-bottom: 0; }
</style>
