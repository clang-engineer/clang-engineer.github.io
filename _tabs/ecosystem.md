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

GitHub 인기 프로젝트와 분야별 개발 도구·플러그인의 순위 및 성장 추이를 살펴봅니다. Chrome 확장 프로그램은 웹 스토어의 표시 사용자 수를 기준으로 비교합니다.

코딩 폰트는 GitHub 검색으로 발견한 저장소의 인기도 순위이며 가독성 점수가 아닙니다. 여러 서체를 담은 저장소는 전체 Stars로 집계되고, 검색에 잡히지 않는 폰트는 누락될 수 있습니다. 실제 글자 모양은 [폰트 견본]({{ '/fonts/' | relative_url }})에서 별도로 비교하세요.

<ecosystem-rankings community-src="{{ '/data/community.json' | relative_url }}?v={{ site.time | date: '%s' }}" default-period="0" owners-src="{{ '/data/ranking-owners.json' | relative_url }}?v={{ site.time | date: '%s' }}" src="{{ '/data/ranking-index.json' | relative_url }}?v={{ site.time | date: '%s' }}" tldr-catalog="{{ '/data/tool-catalog.json' | relative_url }}"></ecosystem-rankings>

<script type="module" src="https://cdn.jsdelivr.net/gh/clang-engineer/ecosystem-rankings@6abd8023fd7a9a6336c7ff0118b957c9af85aff9/viewer/element.js?v=20261219-chrome-growth"></script>

<dialog id="ranking-category-dialog" aria-labelledby="ranking-category-heading">
  <form method="dialog" class="ranking-picker-header">
    <h2 id="ranking-category-heading">랭킹 분야</h2>
    <button type="submit" aria-label="닫기" autofocus>×</button>
  </form>
  <div class="ranking-picker-groups"></div>
</dialog>

<script type="module">
  import { rankingCategoryIcon } from "{{ '/assets/js/radar-category-icons.mjs' | relative_url }}";
  const rankings = document.querySelector('ecosystem-rankings');
  const dialog = document.querySelector('#ranking-category-dialog');
  const groups = dialog.querySelector('.ranking-picker-groups');

  if (rankings && typeof dialog.showModal === 'function') {
    const categoryLabel = option => option?.textContent?.trim() || '분야 선택';

    function setCategoryLabel(container, option) {
      const name = categoryLabel(option);
      const id = option?.value || '';
      const group = option?.parentElement?.label || '';
      const iconName = rankingCategoryIcon(id, group);
      if (container.dataset.categoryIcon === iconName && container.textContent === name) return;
      container.dataset.categoryIcon = iconName;
      const icon = document.createElement('i');
      icon.className = 'fa-solid fa-' + iconName + ' ranking-category-icon';
      icon.setAttribute('aria-hidden', 'true');
      const text = document.createElement('span');
      text.className = 'ranking-picker-name';
      text.textContent = name;
      container.replaceChildren(icon, text);
    }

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
        const label = document.createElement('span');
        label.className = 'ranking-picker-label';
        setCategoryLabel(label, option);
        button.append(label);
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
      const sections = new Map();
      for (const option of select.options) {
        const parent = option.parentElement;
        const title = parent?.tagName === 'OPTGROUP' ? parent.label : '기타 분야';
        if (!sections.has(title)) sections.set(title, []);
        sections.get(title).push(option);
      }
      for (const [title, options] of sections) addGroup(title, options, select.value);
      dialog.showModal();
      groups.querySelector('[aria-current="true"]')?.focus();
    }

    function enhanceSelect() {
      const select = rankings.querySelector('select[data-category]');
      if (!select) return;
      const existing = select.parentElement.nextElementSibling;
      if (existing?.matches('.ranking-picker-trigger')) {
        const current = existing.querySelector('.ranking-picker-current');
        if (current) setCategoryLabel(current, select.selectedOptions[0]);
        return;
      }
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'ranking-picker-trigger';
      const current = document.createElement('span');
      current.className = 'ranking-picker-current ranking-picker-label';
      setCategoryLabel(current, select.selectedOptions[0]);
      const caption = document.createElement('span');
      caption.className = 'ranking-picker-caption';
      caption.textContent = '분야';
      button.append(caption, current);
      select.addEventListener('change', () => {
        setCategoryLabel(current, select.selectedOptions[0]);
      });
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
<script type="module">
  const rankings = document.querySelector('ecosystem-rankings');
  const projectCommands = new Map();
  const pages = new Map();
  const repository = /^https:\/\/github\.com\/([^/#?]+\/[^/#?]+)\/?$/i;
  const commandPath = /^(?:(?:common|linux|osx|windows|freebsd|openbsd|netbsd|android|sunos)\/)?[a-zA-Z0-9_.+-]+$/;

  function enhanceDialog(dialog) {
    if (dialog.dataset.tldrEnhanced) return;
    const command = projectCommands.get(dialog.getAttribute('aria-label')?.toLowerCase());
    const tabs = dialog.querySelector('.er-dialog-tabs');
    const panel = dialog.querySelector('.er-dialog-panel');
    if (!command || !tabs || !panel) return;
    dialog.dataset.tldrEnhanced = 'true';
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = 'tldr';
    button.setAttribute('aria-pressed', 'false');
    tabs.append(button);
    let selection = 0;
    tabs.addEventListener('click', event => {
      if (event.target !== button) {
        selection++;
        button.setAttribute('aria-pressed', 'false');
      }
    });
    button.addEventListener('click', async () => {
      const current = ++selection;
      tabs.querySelectorAll('[data-tab]').forEach(tab => tab.setAttribute('aria-pressed', 'false'));
      button.setAttribute('aria-pressed', 'true');
      panel.replaceChildren();
      const status = document.createElement('p');
      status.textContent = 'tldr 예시를 불러오는 중…';
      panel.append(status);
      try {
        if (!pages.has(command)) pages.set(command, loadPage(command));
        const page = await pages.get(command);
        if (selection !== current || !panel.isConnected) return;
        panel.replaceChildren();
        if (!page) {
          status.textContent = '이 명령의 tldr 페이지가 없습니다.';
          panel.append(status);
          return;
        }
        const heading = document.createElement('h3');
        heading.textContent = `${command} · tldr`;
        const list = document.createElement('ol');
        list.className = 'er-tldr-examples';
        for (const example of page.examples) {
          const item = document.createElement('li');
          const description = document.createElement('p');
          description.textContent = example.description;
          const pre = document.createElement('pre');
          const code = document.createElement('code');
          code.textContent = example.command;
          pre.append(code);
          item.append(description, pre);
          list.append(item);
        }
        const source = document.createElement('p');
        const link = document.createElement('a');
        link.href = `https://github.com/tldr-pages/tldr/blob/main/pages/${page.path}.md`;
        link.target = '_blank';
        link.rel = 'noopener noreferrer';
        link.textContent = 'tldr-pages 원문 · 기여자 ↗';
        const license = document.createElement('a');
        license.href = 'https://creativecommons.org/licenses/by/4.0/';
        license.target = '_blank';
        license.rel = 'noopener noreferrer';
        license.textContent = 'CC BY 4.0';
        source.append(link, ' · ', license);
        panel.append(heading, list, source);
      } catch {
        pages.delete(command);
        if (selection !== current || !panel.isConnected) return;
        status.textContent = 'tldr를 불러오지 못했습니다. 탭을 다시 누르면 재시도합니다.';
      }
    });
  }

  async function loadPage(command) {
    const paths = command.includes('/') ? [command] : ['common', 'linux', 'osx', 'windows'].map(platform => `${platform}/${command}`);
    for (const path of paths) {
      const response = await fetch(`https://raw.githubusercontent.com/tldr-pages/tldr/main/pages/${path}.md`, {
        signal: AbortSignal.timeout(10000)
      });
      if (response.status === 404) continue;
      if (!response.ok) throw new Error('tldr request failed');
      const lines = (await response.text()).split(/\r?\n/);
      const examples = [];
      let description = '';
      for (const line of lines) {
        if (line.startsWith('- ')) description = line.slice(2).trim();
        const match = /^\s*`([^`]+)`\s*$/.exec(line);
        if (match) {
          examples.push({ description, command: match[1] });
          description = '';
        }
        if (examples.length === 6) break;
      }
      return { path, examples };
    }
    return null;
  }

  if (rankings) {
    const observer = new MutationObserver(() => {
      rankings.querySelectorAll('.er-project-dialog').forEach(enhanceDialog);
    });
    observer.observe(rankings, { childList: true });
    try {
      const response = await fetch(rankings.getAttribute('tldr-catalog'));
      if (!response.ok) throw new Error('catalog request failed');
      const catalog = await response.json();
      const entries = catalog.tool_map.categories.flatMap(category => [
        ...(category.commands || []), ...(category.relations || [])
      ]);
      const commands = new Map();
      for (const entry of entries) {
        const name = entry.name || entry.to;
        if (name && commandPath.test(entry.tldr || '')) commands.set(name.toLowerCase(), entry.tldr);
      }
      for (const entry of entries) {
        const match = repository.exec(entry.url || '');
        const command = entry.tldr || commands.get((entry.name || entry.to || '').toLowerCase());
        if (match && commandPath.test(command || '')) {
          projectCommands.set(match[1].toLowerCase(), command);
        }
      }
      rankings.querySelectorAll('.er-project-dialog').forEach(enhanceDialog);
    } catch (error) {
      console.warn('tldr catalog unavailable:', error);
    }
  }
</script>

<style>
  .rankings-page .er-tldr-examples { padding-inline-start: 1.5rem; }
  .rankings-page .er-tldr-examples li { padding: .35rem 0; }
  .rankings-page .er-tldr-examples p { margin-bottom: .3rem; }
  .rankings-page .er-tldr-examples pre { overflow-x: auto; margin: 0; }
</style>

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
  .ranking-picker-label {
    display: flex;
    align-items: center;
    gap: .5rem;
    min-width: 0;
  }
  .ranking-category-icon {
    flex: 0 0 1.1rem;
    width: 1.1rem;
    text-align: center;
    font-size: .85rem;
    color: var(--text-muted-color, GrayText);
  }
  .ranking-picker-trigger .ranking-picker-name {
    min-width: 0;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    font-weight: 650;
  }
  #ranking-category-dialog button[aria-current="true"] .ranking-category-icon {
    color: var(--link-color, #448aff);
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
    box-sizing: border-box;
    width: min(76rem, calc(100% - 2rem));
    max-width: none;
    max-height: 90vh;
    max-height: 90dvh;
    padding: 0;
    border: 1px solid var(--main-border-color, #888);
    border-radius: 1rem;
    background: var(--main-bg, Canvas);
    color: var(--text-color, CanvasText);
    box-shadow: 0 1.5rem 5rem rgb(0 0 0 / 28%);
    overflow-y: auto;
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
    column-width: 15rem;
    column-gap: .75rem;
    padding: 1rem 1.2rem 1.2rem;
  }
  .ranking-picker-groups section {
    break-inside: avoid;
    margin-block-end: .75rem;
    padding: .65rem;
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
    min-height: 2.25rem;
    padding: .3rem .5rem;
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
    #ranking-category-dialog {
      width: calc(100% - 1rem);
      max-height: 94vh;
      max-height: 94dvh;
    }
    .ranking-picker-groups { column-count: 1; column-width: auto; padding: .75rem; }
    #ranking-category-dialog .ranking-picker-items button { min-height: 2.75rem; }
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
  <p>GitHub 분야는 GitHub 검색과 선별된 저장소 목록을 기반으로 집계합니다. 모바일 SSH 분야는 미국 App Store 공개 검색 API의 누적 평가 수와 평균 평점을 수집합니다. 수집 범위와 최소 Stars 기준은 분야별로 다릅니다. 전체 랭킹은 포크 및 아카이브를 제외한 3만 Stars 이상 저장소 중 최대 1,000개를 검색합니다.</p>
  <p>플러그인 분야에는 매니저와 설정 프레임워크도 포함됩니다. Stars는 저장소 단위로 집계하며, 관련 분야에 중복 표시될 수 있습니다.</p>
  <p>Herdr Plugins는 관련 검색 결과에서 <code>herdr-plugin.toml</code>의 필수 정보와 실행 항목을 확인한 저장소를 집계합니다. 하위 폴더의 플러그인과 설치 가능한 예제 모음도 포함될 수 있습니다. 실제 설치·실행 여부나 버전 호환성까지 보장하는 목록은 아닙니다.</p>
  <p>기본 종합 순위는 분야 내 누적 인기도 순위 30%와 월평균 인기도 순위 70%의 가중평균입니다. App Store 분야는 Stars 대신 평가 수를 사용합니다. 동점이면 누적 Stars가 높은 저장소를 우선합니다. 월평균은 생성 이후 평균이며 최소 1개월을 적용합니다. 생성일 미확인 항목은 월평균 최하위 다음 순위로 계산합니다.</p>
  <p>7·30·90일 순위는 수집된 과거 Stars 또는 App Store 평가 수 기록과 비교합니다. 기록이 부족하면 누적 순위를 표시합니다. 이번 수집에서 갱신하지 못한 GitHub 항목은 ‘이전 수집값’으로 표시하고 기간별 증가량에서 제외합니다.</p>
  <p>Stars는 관심도 지표이며 품질, 유지보수 상태, 실제 사용량을 의미하지 않습니다. 검색 범위에 따라 누락이나 오분류가 있을 수 있습니다.</p>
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
