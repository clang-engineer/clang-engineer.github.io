"""Merge independently collected Chrome snapshots into the published ranking index."""
import json
import re
import subprocess
from datetime import date, timedelta
from decimal import Decimal
from urllib.parse import urlparse, unquote

GROWTH_PERIODS = (7, 30, 90)

def snapshot_day(snapshot):
    return date.fromisoformat(snapshot['updatedAt'][:10])

def git_snapshots(path, current_day):
    """Read committed observations from the existing snapshot file, no new API."""
    try:
        root = subprocess.check_output(['git', '-C', str(path.resolve().parent), 'rev-parse', '--show-toplevel'], text=True, stderr=subprocess.DEVNULL).strip()
        from pathlib import Path
        relative = path.resolve().relative_to(Path(root)).as_posix()
        revisions = subprocess.check_output(['git', '-C', root, 'log', '-n', '120', '--format=%H', '--', relative], text=True).splitlines()
    except (OSError, ValueError, subprocess.CalledProcessError):
        return []
    snapshots = []
    earliest = current_day - timedelta(days=max(GROWTH_PERIODS))
    for revision in revisions:
        try:
            snapshot = json.loads(subprocess.check_output(['git', '-C', root, 'show', f'{revision}:{relative}'], text=True, stderr=subprocess.DEVNULL))
            day = snapshot_day(snapshot)
            if earliest <= day < current_day:
                snapshots.append(snapshot)
        except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError):
            continue
    return snapshots

def observed_counts(snapshot):
    counts = {}
    for category in snapshot['categories']:
        for item in category['items']:
            identifier = store_id(item.get('url'))
            if not identifier:
                continue
            values = counts.setdefault(identifier, {})
            for metric in ('displayUsers', 'displayRatings'):
                value = users_value(item.get(metric))
                if value is not None:
                    values.setdefault(metric, value)
    return counts

def add_growth(snapshot, history):
    current_day = snapshot_day(snapshot)
    previous = {}
    for older in sorted(history, key=lambda row: row['updatedAt'], reverse=True):
        day = snapshot_day(older)
        if day < current_day and day not in previous:
            previous[day] = observed_counts(older)
    for category in snapshot['categories']:
        category['chromeGrowth'] = True
        for item in category['items']:
            item['growth'] = {}
            identifier = store_id(item.get('url'))
            for period in GROWTH_PERIODS:
                baseline = previous.get(current_day - timedelta(days=period), {}).get(identifier, {})
                change = {}
                for metric, key in (('displayUsers', 'users'), ('displayRatings', 'ratings')):
                    # Use the same extension's observed values, never assume a missing count is zero.
                    now = users_value(item.get(metric))
                    before = baseline.get(metric)
                    if now is not None and before is not None:
                        change[key] = int(now - before)
                if change:
                    item['growth'][str(period)] = change

# Explicit links verified in the respective projects' README files.
REPO_STORE_IDS = {
    'alyssaxuu/screenity': 'kbbdabhdfibnancpjfhlkhafgdilcnji',
    'alyssaxuu/omni': 'mapjgeachilmcbbokkgcbgpbakaaeehi',
}

def store_id(url):
    if not isinstance(url, str):
        return None
    try:
        parsed = urlparse(url)
    except ValueError:
        return None
    if parsed.scheme != 'https' or parsed.netloc not in ('chromewebstore.google.com', 'chrome.google.com'):
        return None
    match = re.fullmatch(r'/(?:webstore/)?detail/(?:[^/]+/)?([a-p]{32})/?', parsed.path)
    return match.group(1) if match else None


def users_value(label):
    """Compare displayed counts without inventing precision."""
    if not isinstance(label, str):
        return None
    match = re.fullmatch(r'(\d+(?:\.\d+)?)([KMB]?)\+?', label.replace(',', '').strip(), re.I)
    if not match:
        return None
    return Decimal(match[1]) * {'': 1, 'K': 1000, 'M': 1000000, 'B': 1000000000}[match[2].upper()]

def all_extensions(categories, updated_at):
    unique = {}
    for category in categories:
        for item in category['items']:
            identifier = store_id(item.get('url'))
            if not identifier:
                continue
            # Prefer a valid observation over an unavailable count; if two valid
            # observations differ within one snapshot, retain the first one.
            previous = unique.get(identifier)
            if previous is None or (users_value(previous.get('displayUsers')) is None
                                    and users_value(item.get('displayUsers')) is not None):
                unique[identifier] = dict(item)
    ranked = [item for item in unique.values() if users_value(item.get('displayUsers')) is not None]
    ranked.sort(key=lambda item: (-users_value(item['displayUsers']), item['id']))
    previous_value, rank = None, None
    for index, item in enumerate(ranked, 1):
        value = users_value(item['displayUsers'])
        if value != previous_value:
            rank = index
        item['rank'] = rank
        previous_value = value
    unranked = [item for item in unique.values() if users_value(item.get('displayUsers')) is None]
    for item in unranked:
        item['rank'] = None
        item['displayUsers'] = None
    unranked.sort(key=lambda item: item['id'])
    return {
        'id': 'chrome-all', 'name': 'All Extensions', 'group': 'Browser Extensions',
        'source': 'chrome-web-store', 'metric': 'displayUsers', 'snapshotOnly': True,
        'chromeGrowth': any(c.get('chromeGrowth') for c in categories),
        'updatedAt': updated_at, 'searches': ['분야별 수집 결과 통합 · 중복 제거'],
        'coverage': {
            'scope': 'deduplicated-collected-items',
            'discovered': len(unique), 'attempted': len(unique), 'ranked': len(ranked),
            'partial': len(ranked) < len(unique) or any(c.get('coverage', {}).get('partial') for c in categories),
        },
        'items': ranked + unranked,
    }

def merge(data, path, history=None):
    github = next((c for c in data['categories'] if c['id'] == 'browser-extensions'), None)
    if not path.exists():
        if github:
            github['name'] = 'Browser Extensions (GitHub · Chrome 수집 대기)'
        return data
    try:
        snapshot = json.loads(path.read_text(encoding='utf-8'))
        chrome = snapshot['categories']
        if not isinstance(chrome, list) or not chrome:
            raise ValueError('empty snapshot')
        if any(c.get('source') != 'chrome-web-store' or not c.get('snapshotOnly') or not isinstance(c.get('items'), list) for c in chrome):
            raise ValueError('invalid Chrome category')
        if len({c['id'] for c in chrome}) != len(chrome) or any(c['id'] in {g['id'] for g in data['categories']} for c in chrome):
            raise ValueError('duplicate category id')
    except (OSError, ValueError, KeyError, TypeError) as error:
        print('Chrome Web Store snapshot unavailable:', error)
        if github:
            github['name'] = 'Browser Extensions (GitHub · Chrome 수집 오류)'
        return data
    try:
        day = snapshot_day(snapshot)
        add_growth(snapshot, git_snapshots(path, day) if history is None else history)
    except (ValueError, KeyError, TypeError) as error:
        print('Chrome growth history unavailable:', error)
    candidates = {}
    for item in (github or {}).get('items', []):
        identifier = REPO_STORE_IDS.get(item['id'].lower()) or store_id(item.get('homepage'))
        if identifier and isinstance(item.get('stars'), int):
            candidates.setdefault(identifier, {})[item['id']] = item['stars']
    for category in chrome:
        category['updatedAt'] = snapshot.get('updatedAt')
        category['searches'] = [unquote(urlparse(url).path.removeprefix('/search/')) for url in category.get('sourceUrls', [])]
        for item in category['items']:
            identifier = store_id(item.get('url'))
            exact = candidates.get(identifier, {})
            reverse = item.pop('github', None)
            # Independently verified reverse links may be outside the GitHub ranking.
            # Conflicting or ambiguous evidence must not produce a repository link.
            if item.get('githubMatchAmbiguous'):
                continue
            if (isinstance(reverse, dict) and reverse.get('verifiedBy') == 'reciprocal-store-link'
                    and isinstance(reverse.get('id'), str)
                    and re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', reverse['id'])
                    and type(reverse.get('stars')) is int and reverse['stars'] >= 0):
                if not exact or all(repo.lower() == reverse['id'].lower() for repo in exact):
                    item['github'] = reverse
                continue
            if len(exact) == 1:
                repo, stars = next(iter(exact.items()))
                item['github'] = {'id': repo, 'stars': stars}
    chrome.insert(0, all_extensions(chrome, snapshot.get('updatedAt')))
    categories = []
    for category in data['categories']:
        if category['id'] == 'browser-extensions':
            categories.extend(chrome)
        else:
            categories.append(category)
    if not github:
        categories.extend(chrome)
    data['categories'] = categories
    return data
