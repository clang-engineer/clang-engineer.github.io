"""Merge independently collected Chrome snapshots into the published ranking index."""
import json
import re
from decimal import Decimal
from urllib.parse import urlparse, unquote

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
        'updatedAt': updated_at, 'searches': ['분야별 수집 결과 통합 · 중복 제거'],
        'coverage': {
            'scope': 'deduplicated-collected-items',
            'discovered': len(unique), 'attempted': len(unique), 'ranked': len(ranked),
            'partial': len(ranked) < len(unique) or any(c.get('coverage', {}).get('partial') for c in categories),
        },
        'items': ranked + unranked,
    }

def merge(data, path):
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
