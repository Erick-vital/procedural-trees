"""S5. Claros repetibles con el mismo presupuesto y los mismos apoyos de S4."""
import json
import math
import unittest

from PIL import Image
from test_willow_dome import reference
from treegen.blueprints import ROOT
from treegen.willow_layers import prepare, VERSION
from treegen.willow_openings import validate, windows, difference
from treegen.willow_openings_evaluation import compare, visibility
from treegen.willow_wind import layers_attributes


class OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source,cls.recipe,cls.openings = [
            json.loads((ROOT/f'configs/verification/willow-{k}.json').read_text())
            for k in ('dome','layers','openings')]

    def test_four_adults(self):
        for name in ('pilot','control-01','control-02','control-03'):
            with self.subTest(seed=name):
                resolved = reference(name)
                old = prepare(resolved,self.source,self.recipe,'optimized')
                tips = []
                for quality,total in [('optimized',6994),('detail',11806)]:
                    new = prepare(resolved,self.source,self.recipe,quality,openings=self.openings)
                    self.assertEqual(sum(len(m['polygons']) for m in new['wood']+new['foliage']),total)
                    self.assertEqual([c for c in old['foliage'] if '/g' in c['source_support_id']],
                                     [c for c in new['foliage'] if '/g' in c['source_support_id']])
                    adjusted = []
                    tips.append([])
                    for a,b in zip(old['structure']['branches'],new['structure']['branches'],strict=True):
                        if a['role'] != 'strand':
                            self.assertEqual(a,b)
                            continue
                        self.assertEqual(a['points_m'][:2],b['points_m'][:2])
                        start,end = a['points_m'][-1],b['points_m'][-1]
                        tips[-1].append(end)
                        self.assertLessEqual(math.dist(start[:2],end[:2]),self.openings['spread_m']+1e-9)
                        self.assertGreaterEqual(end[2],start[2])
                        self.assertTrue(all(p[2]>q[2] for p,q in zip(b['points_m'],b['points_m'][1:])))
                        if start[2]>=self.openings['clearance_m']:
                            self.assertEqual(start,end)
                        adjusted.append(end[2]-start[2])
                    self.assertLess(sum(v>0 for v in adjusted),42)
                    self.assertGreater(max(adjusted),1.)
                self.assertEqual(*tips)

    def test_rotation(self):
        # El conjunto de claros gira con el árbol y cruza el corte de ±π.
        tips = [(-3.13,2.),(.15,1.),(-.3,2.),(1.32,.1),(.72,1.2)]
        a = windows(tips,.48)
        for angle in (.3,2.,-2.7,math.pi):
            b = windows([(t+angle,w) for t,w in tips],.48)
            for t in a:
                self.assertLess(min(abs(difference(t+angle,u)) for u in b),1e-9)

    def test_reproduction_and_wind(self):
        def pilot(paint):
            return prepare(reference('pilot',paint),self.source,self.recipe,'detail',openings=self.openings)
        new = pilot(2718)
        self.assertEqual(new,pilot(2718))
        self.assertEqual(new['structure'],pilot(2719)['structure'])
        with self.assertRaises(ValueError):
            layers_attributes(new,self.recipe)
        wood,leaves = layers_attributes(new,self.recipe,openings=self.openings)
        self.assertEqual((len(wood),len(leaves)),(2367,13032))

    def test_invalid(self):
        for key,value in [('half_angle_deg',90),('spread_m',-1),('clearance_m',math.nan),
                          ('spread_m',True),('source','other'),('extra',0)]:
            with self.assertRaises(ValueError):
                validate(dict(self.openings,**{key:value}),VERSION)

    def test_mask(self):
        image = Image.new('RGB',(1280,800),(215,227,220))
        for i,p in enumerate([(255,0,0),(0,255,0),(0,0,255),(191,64,64),(32,224,32)]):
            image.putpixel((i,0),p)
        self.assertEqual(visibility(image),(1,2))
        a = dict(low_wood_px=[10,20],foliage_px=[150,250])
        b = dict(low_wood_px=[25,20],foliage_px=[100,200])
        result = compare(a,b)
        self.assertEqual(result['low_wood'],dict(delta_pct=50.,more=1,same=1))
        self.assertAlmostEqual(result['foliage']['delta_pct'],-25.)
