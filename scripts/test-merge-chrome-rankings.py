import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
spec = importlib.util.spec_from_file_location('merge_chrome', Path(__file__).with_name('merge-chrome-rankings.py'))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
class MergeTest(unittest.TestCase):
    def test_snapshot_and_verified_mapping(self):
        github = {'categories': [{'id': 'other', 'items': []}, {'id': 'browser-extensions', 'items': [{'id':'alyssaxuu/screenity','stars':19070}, {'id':'owner/other','stars':100,'homepage':'https://chromewebstore.google.com/detail/'+'a'*32}]}]}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'snapshot.json'
            snapshot={'updatedAt':'2026-12-19','categories':[{'id':'chrome-capture','source':'chrome-web-store','snapshotOnly':True,'items':[{'id':'one','url':'https://chromewebstore.google.com/detail/screenity/kbbdabhdfibnancpjfhlkhafgdilcnji','rank':1,'displayUsers':'2M'},{'id':'two','url':'https://chromewebstore.google.com/detail/'+'a'*32,'rank':2,'displayUsers':'1M'}]}]}
            path.write_text(json.dumps(snapshot))
            result=mod.merge(github,path)
            self.assertEqual([c['id'] for c in result['categories']], ['other','chrome-all','chrome-capture'])
            items=result['categories'][2]['items']
            self.assertEqual(items[0]['github']['stars'],19070)
            self.assertEqual(items[1]['github']['id'],'owner/other')
            self.assertEqual(items[0]['displayUsers'],'2M')
    def test_all_deduplicates_and_recalculates_ties(self):
        def item(identifier, label, rank):
            return {'id':'chrome-web-store:'+identifier,
                    'url':'https://chromewebstore.google.com/detail/'+identifier,
                    'displayUsers':label, 'rank':rank}
        first = {'items':[item('a'*32,None,None),item('b'*32,'900K',1),item('c'*32,'1M',1)]}
        second = {'items':[item('a'*32,'1,000,000',2),item('c'*32,'1M',1),item('d'*32,None,None)]}
        result = mod.all_extensions([first,second], '2026-12-19')
        self.assertEqual(result['id'],'chrome-all')
        self.assertEqual(result['coverage']['discovered'],4)
        self.assertEqual(result['coverage']['ranked'],3)
        self.assertEqual([i['rank'] for i in result['items']],[1,1,3,None])
        self.assertEqual([i['displayUsers'] for i in result['items']],['1,000,000','1M','900K',None])
        self.assertIsNone(first['items'][0]['rank'])
        self.assertEqual(mod.users_value('1.2m'),1200000)
        self.assertEqual(mod.users_value('100K+'),100000)
        self.assertIsNone(mod.users_value('unknown'))
    def test_missing_preserves_github(self):
        with tempfile.TemporaryDirectory() as tmp:
            data={'categories':[{'id':'browser-extensions','items':[]}]}
            result=mod.merge(data,Path(tmp)/'missing.json')
            self.assertEqual(result['categories'][0]['id'],'browser-extensions')
            self.assertIn('대기',result['categories'][0]['name'])
if __name__ == '__main__':
    unittest.main()
