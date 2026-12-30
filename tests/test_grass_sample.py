"""G0: límites, distribución determinista y láminas UV no degeneradas."""
import copy
import json
import math
from pathlib import Path
import unittest
from treegen.grass_sample import atlas_regions,build,validate_config
ROOT=Path(__file__).resolve().parents[1]

class GrassTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config=json.loads((ROOT/'configs/grass/sample-v1.json').read_text())
        cls.regions=atlas_regions(ROOT/cls.config['texture'])

    def test_geometry_budget_roots_uv_and_determinism(self):
        signatures=set();original=copy.deepcopy(self.regions)
        for seed in self.config['seeds']:
            d=build(seed,self.regions);self.assertEqual(d,build(seed,self.regions));self.assertEqual(d['triangles'],12)
            self.assertEqual(sum(len(f)-2 for p in d['panels'] for f in p['polygons']),12)
            for p in d['panels']:
                self.assertEqual(len(p['vertices']),6);self.assertTrue(all(math.isfinite(v) for xyz in p['vertices'] for v in xyz))
                self.assertEqual(min(v[2] for v in p['vertices']),0);self.assertLessEqual(max(v[2] for v in p['vertices']),.42)
                self.assertTrue(all(0<=v<=1 for uv in p['uv'] for v in uv))
                for f in p['polygons']:
                    a,b,c=[p['vertices'][i] for i in f[:3]];u=[y-x for x,y in zip(a,b)];v=[y-x for x,y in zip(a,c)]
                    self.assertGreater(sum((u[(i+1)%3]*v[(i+2)%3]-u[(i+2)%3]*v[(i+1)%3])**2 for i in range(3)),1e-10)
            signatures.add(json.dumps(d,sort_keys=True))
        self.assertEqual(len(signatures),4);self.assertEqual(self.regions,original)

    def test_rejects_invalid_or_unbounded_work(self):
        for key,v in [('patch_count',129),('patch_count',True),('patch_seed',-1),('seeds',[1,1,2,3]),('height_m',float('nan')),('patch_radius_m',1000),('texture','/tmp/other.png')]:
            c=copy.deepcopy(self.config);c[key]=v
            with self.subTest(key=key),self.assertRaises(ValueError):validate_config(c)
        validate_config(self.config)
        for seed in [True,-1,2**31]:
            with self.assertRaises(ValueError):build(seed,self.regions)
        for height in [True,0,100,float('inf')]:
            with self.assertRaises(ValueError):build(1,self.regions,height)
        bad=copy.deepcopy(self.regions);bad[0]['uv']=[1,0,0,1]
        with self.assertRaises(ValueError):build(0,bad)

    def test_atlas_regions_separate_and_grounded_in_paint(self):
        from PIL import Image
        im=Image.open(ROOT/self.config['texture']).convert('RGBA')
        for r in self.regions:
            l,t,right,b=r['bounds_px'];self.assertGreater(right,l);self.assertGreater(b,t)
            self.assertTrue(any(im.getpixel((x,b-1))[3]>=128 for x in range(l,right)))
        for a,b in zip(self.regions,self.regions[1:]):self.assertNotEqual(a['bounds_px'],b['bounds_px'])

if __name__=='__main__':unittest.main()
