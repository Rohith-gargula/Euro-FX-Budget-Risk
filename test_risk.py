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
        self.assertEqual(len(visuals),16)
        for p in visuals:
            for role in json.loads(p.read_text())['visual']['query']['queryState'].values():
                table,key=role['projections'][0]['queryRef'].split('.')
                self.assertIn(key,tables[table])

    def test_desktop_queries(self):
        m=json.loads(Path('PowerBI/Treasury.SemanticModel/model.bim').read_text())['model']
        self.assertEqual(m['defaultPowerBIDataSourceVersion'],'powerBI_V3')
        order=next(a['value'] for a in m['annotations'] if a['name']=='PBI_QueryOrder')
        self.assertEqual(json.loads(order),['Currency','Cover'])
        for t,n in zip(m['tables'],[6,5],strict=True):
            part=t['partitions'][0]
            self.assertEqual(t['name'],part['name'])
            self.assertEqual(part['source']['type'],'m')
            lines=part['source']['expression']
            self.assertEqual(lines[0],'let')
            self.assertEqual(lines[-1].strip(),'Source')
            self.assertEqual(lines[1].count('{"'),n)

    def test_coverage_order_and_gap(self):
        rows=[r for r in read('scenarios') if r['premium_bps']=='25']
        self.assertEqual([int(r['cover_pct']) for r in rows],[0,25,50,75,100])
        self.assertEqual([r['cover_pct'] for r in rows if float(r['gap_10pct_drop_EUR'])==0],['75','100'])
        table=json.loads(Path('PowerBI/Treasury.SemanticModel/model.bim').read_text())['model']['tables'][1]
        self.assertEqual(table['columns'][0]['sortByColumn'],'CoverageRank')

    def test_layout(self):
        for p in Path('PowerBI').rglob('page.json'):
            boxes=[]
            for v in p.parent.rglob('visual.json'):
                a=json.loads(v.read_text())['position']
                x,y=a['x'],a['y']
                r,b=x+a['width'],y+a['height']
                self.assertTrue(0<=x<r<=1280 and 0<=y<b<=720)
                for l,t,w,h in boxes:
                    self.assertTrue(r<=l or b<=t or x>=w or y>=h)
                boxes.append((x,y,r,b))
            self.assertEqual(len(boxes),8)

    def test_rank_is_materialized_in_power_query(self):
        model=json.loads(Path('PowerBI/Treasury.SemanticModel/model.bim').read_text())
        cover=next(t for t in model['model']['tables'] if t['name']=='Cover')
        source=cover['partitions'][0]['source']['expression'][1]
        self.assertIn('Source = Table.AddIndexColumn(#table(',source)
        self.assertTrue(source.endswith(', "CoverageRank", 0, 1, Int64.Type)'))
        import re
        self.assertEqual(re.findall(r'"(\d+%)"',source),['0%','25%','50%','75%','100%'])
