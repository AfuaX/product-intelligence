import unittest
import pandas as pd
from insights import interpret
class TestInsights(unittest.TestCase):
    def test_weighted_ctr(self):
        g=pd.DataFrame({'day':pd.to_datetime(['2026-01-01','2026-01-02']),'Impressions':[100,900],'Clicks':[50,0]})
        self.assertIn('5.00%',interpret('daily',g)[0])
        self.assertIn('50.00%',interpret('daily',g.iloc[:1])[0])
    def test_empty(self):
        self.assertIn('No usable',interpret('daily',pd.DataFrame(columns=['day','Impressions','Clicks']))[0])
    def test_anomaly(self):
        d=pd.Series([.1]*6); self.assertIn('0 evaluable',interpret('anomaly',(d,d*float('nan'),d>1))[0])
    def test_category(self):
        g=pd.DataFrame({'category':['A','B'],'CTR':[.1,.2],'Impressions':[100,10]}); self.assertIn('B (20.00%, 10 impressions)',interpret('category',g)[0])
    def test_retention(self):
        self.assertIn('none',interpret('retention',pd.DataFrame({7:[float('nan')]}))[0])
    def test_other_charts(self):
        for k in ['events','funnel','overlap','checks']: self.assertEqual(len(interpret(k,(['a','b'],[10,2]))),3)
        g=pd.DataFrame({'cluster':['0','1'],'ctr':[.1,.2],'impressions':[10,20],'days':[1,2]}); self.assertIn('cluster 1',interpret('cluster',g)[0])
        self.assertIn('plausible',interpret('experiment',('CTR',{'effect':.01,'low':-.01,'high':.03},100,'pp'))[1])
