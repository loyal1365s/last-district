import unittest
from fit import *
here=Path(__file__).resolve().parent
cat=json.loads((here/'catalog.json').read_text())
words=json.loads((here/'locale.json').read_text())
data=tape_data(here.parents[1]/'app/FittingRoom/Source/FittingRoom/Tapes.inl')
base=measure(data,[0]*16)
class FitTests(unittest.TestCase):
    def test_catalog(self):
        self.assertEqual(set(cat),{'tee','shirt','trousers','jeans','jacket'})
        for g,(slot,src,spec,k,t) in cat.items():
            self.assertIn(slot,['top','bottom'])
            self.assertTrue(0<k<=1 and .0005<t<.004 and src and spec)
            for zone in spec:
                sequence=[assess(cat[g],size,base)[zone][0] for size in sizes]
                self.assertTrue(all(a<b for a,b in zip(sequence,sequence[1:])))
    def test_ease(self):
        for size,state in [('S','tight'),('M','regular'),('XL','loose')]:
            dim,ease,result=assess(cat['tee'],size,base)['chest']
            self.assertAlmostEqual(dim-ease,82.18208,places=4)
            self.assertEqual(result,state)
        self.assertEqual(assess(cat['tee'],'M',dict(base,chest=112))['chest'][2],'outside')
    def test_invalid(self):
        for val in [0,-1,math.nan,math.inf,400]:
            with self.assertRaises(ValueError):assess(cat['shirt'],'M',dict(base,waist=val))
        with self.assertRaises(KeyError):assess(cat['shirt'],'XXL',base)
    def test_profiles(self):
        for i,key in [(2,'chest'),(3,'waist'),(9,'span'),(12,'hip')]:
            w=[0]*16;w[i]=.65
            self.assertGreater(abs(measure(data,w)[key]-base[key]),.1)
    def test_translation(self):
        self.assertIn("۱۲٫۴",visual("سینه ۱۲٫۴ سانتی‌متر"))
        self.assertEqual(visual("XL"),"XL")
        self.assertEqual(visual("کت"),"\ufe96\ufb90")
        self.assertEqual(set(words['en']),set(words['fa']))
        for t in words.values():
            self.assertTrue(set(cat)<=set(t) and all(t.values()))
            for item in cat.values():self.assertTrue(set(item[2])<=set(t))
if __name__=='__main__':unittest.main()
