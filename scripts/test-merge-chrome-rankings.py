import importlib.util
import json
from pathlib import Path
import tempfile
import subprocess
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
    def test_reverse_link_preserved_and_conflicts_hidden(self):
        def item(letter, repo, ambiguous=False):
            return {'id':letter,'url':'https://chromewebstore.google.com/detail/'+letter*32,
                    'displayUsers':'100K','github':{'id':repo,'stars':42,'verifiedBy':'reciprocal-store-link'},
                    'githubMatchAmbiguous':ambiguous}
        data={'categories':[{'id':'browser-extensions','items':[
            {'id':'other/conflict','stars':99,'homepage':'https://chromewebstore.google.com/detail/'+'b'*32},
            {'id':'owner/same','stars':99,'homepage':'https://chromewebstore.google.com/detail/'+'c'*32}
        ]}]}
        snapshot={'updatedAt':'2026-12-19','categories':[{'id':'chrome-test','source':'chrome-web-store','snapshotOnly':True,'items':[
            item('a','owner/tool'),item('b','owner/tool'),item('c','owner/same'),item('d','owner/tool',True)
        ]}]}
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'snapshot.json'
            path.write_text(json.dumps(snapshot))
            result=mod.merge(data,path,history=[])
            items=result['categories'][1]['items']
            self.assertEqual(items[0]['github']['id'],'owner/tool')
            self.assertNotIn('github',items[1])
            self.assertEqual(items[2]['github']['stars'],42)
            self.assertNotIn('github',items[3])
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
    def test_growth_exact_dates_and_missing(self):
        def snapshot(day, users, ratings, identifier='a'*32):
            return {'updatedAt':day,'categories':[{'id':'chrome-test','source':'chrome-web-store','snapshotOnly':True,'items':[{'id':identifier,'url':'https://chromewebstore.google.com/detail/'+identifier,'displayUsers':users,'displayRatings':ratings}]}]}
        latest = snapshot('2026-12-19T10:00:00Z','100K','1.2K')
        history = [snapshot('2026-12-12T09:00:00Z','90K','1K'),snapshot('2026-12-12T10:00:00Z','100K','1.1K'),snapshot('2026-11-19','110K','1.3K'),snapshot('2026-09-20',None,'900')]
        mod.add_growth(latest,history)
        self.assertEqual(latest['categories'][0]['items'][0]['growth'], {'7':{'users':0,'ratings':100},'30':{'users':-10000,'ratings':-100},'90':{'ratings':300}})
        self.assertTrue(latest['categories'][0]['chromeGrowth'])
        self.assertTrue(mod.all_extensions(latest['categories'],'2026-12-19')['chromeGrowth'])
        absent = snapshot('2026-12-19','100K','1K','b'*32)
        mod.add_growth(absent,history)
        self.assertEqual(absent['categories'][0]['items'][0]['growth'], {})
    def test_git_history_reads_committed_observations(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            def git(*args):
                subprocess.run(['git','-C',tmp,*args],check=True,capture_output=True)
            git('init')
            git('config','user.name','Test')
            git('config','user.email','test@example.invalid')
            path = root/'chrome-rankings.json'
            prior = {'updatedAt':'2026-12-12','categories':[]}
            path.write_text(json.dumps(prior))
            git('add',path.name)
            git('commit','-m','older observation')
            path.write_text(json.dumps({'updatedAt':'2026-12-19','categories':[]}))
            git('add',path.name)
            git('commit','-m','new observation')
            self.assertEqual(mod.git_snapshots(path,mod.date(2026,12,19)),[prior])
if __name__ == '__main__':
    unittest.main()
