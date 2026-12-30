import csv,json,unittest
from pathlib import Path
from analytics import annual,backtest,quantile

def read(name):
    with open(name+'.csv') as f:return list(csv.DictReader(f))

class Checks(unittest.TestCase):
    def test_calendar(self):
        rows=read('monthly')
        self.assertEqual(len({(r['date'][:7],r['currency']) for r in rows}),798)
        self.assertTrue(all(float(r['rate'])>0 for r in rows))
    def test_nearest_rank(self):
        self.assertEqual(quantile(range(1,61)),57)
    def test_no_future_information(self):
        self.assertEqual(next(backtest(list(enumerate(range(1,61)))+[(60,1000)])),(60,57,1000,1))
    def test_actuals(self):
        rates=read('monthly')
        for r in read('backtest'):
            seq=[float(t['rate']) for t in rates if t['currency']==r['currency'] and t['date']<=r['settlement']]
            self.assertAlmostEqual(float(r['realized']),seq[-2]/seq[-1]-1)
            self.assertAlmostEqual(float(r['forecast95']),sorted(a/b-1 for a,b in zip(seq[-62:-2],seq[-61:-1]))[56])
    def test_coverage(self):
        rows=read('backtest')
        self.assertEqual((len(rows),sum(int(r['exceeded']) for r in rows)),(432,30))
    def test_joint_sampling(self):
        self.assertEqual(annual({'a':[(1,1),(2,-1)],'b':[(1,-1),(2,1)]}),[0]*10000)
    def test_full_cover(self):
        for r in read('scenarios'):
            if r['cover_pct']=='100':
                self.assertEqual(float(r['ES95_EUR']),120*int(r['premium_bps']))
    def test_report(self):
        files=list(Path('PowerBI').rglob('*.*'))
        for p in files:
            if p.is_file():json.loads(p.read_text())
        model=json.loads(Path('PowerBI/Treasury.SemanticModel/model.bim').read_text())
        tables={t['name']:{f['name'] for f in t['columns']+t['measures']} for t in model['model']['tables']}
        visuals=[p for p in files if p.name=='visual.json']
        self.assertEqual(len(visuals),8)
        for p in visuals:
            for role in json.loads(p.read_text())['visual']['query']['queryState'].values():
                table,key=role['projections'][0]['queryRef'].split('.')
                self.assertIn(key,tables[table])
