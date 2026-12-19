"""Merge independently collected Chrome snapshots into the published ranking index."""
import json
import re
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
