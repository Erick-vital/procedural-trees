"""Pruebas del laboratorio de follaje de detalle, sin Blender ni Godot."""
from collections import Counter
from hashlib import sha256
import json
import math
import unittest

from PIL import Image
from treegen.blueprints import ROOT
from treegen.oak_detail_branch import ATLAS, fold_budget, panel, sprig
from treegen.oak_foliage_evaluation import barycentric_uv


class DetailBranchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atlas = json.loads((ROOT/ATLAS/'manifest.json').read_text())

    def test_atlas(self):
        path = ROOT/ATLAS/self.atlas['file']
        self.assertEqual(sha256(path.read_bytes()).hexdigest(), self.atlas['sha256'])
        with Image.open(path) as image:
            self.assertEqual(image.mode, 'RGBA')
            self.assertEqual(image.size, (1254, 1254))
            self.assertEqual(len(self.atlas['tiles']), 16)
            for i,tile in enumerate(self.atlas['tiles']):
                x, y = tile['root_px']
                self.assertGreaterEqual(image.getpixel((x,y))[3], 192)
                self.assertEqual((int(x*4/1254), int(y*4/1254)), (i%4, i//4))
            coverage = [tile['coverage'] for tile in self.atlas['tiles']]
            self.assertLess(max(coverage[:4]), min(coverage[4:12]))
            self.assertLess(max(coverage[4:12]), min(coverage[12:]))

    def test_fold_is_isometric_and_preserves_stem(self):
        anchor = (2., 1., 0.)
        for i, tile in enumerate(self.atlas['tiles']):
            for bend, diagonal in ((0.,0.), (.6,0.), (0.,.4)):
                m = panel(anchor, (0,1,0), (1,0,0), 2., i, tile['root_px'], .65, bend, diagonal)
                self.assertEqual(len(m['polygons']), 4 if bend else 2)
                v = m['vertices']
                self.assertAlmostEqual(sum(math.dist(a,b) for a,b in zip(v[::2], v[2::2])), 2.)
                points = []
                for face in m['polygons']:
                    tri = [(*v[j], *m['uv'][j]) for j in face]
                    w = barycentric_uv(m['root_uv'], tri)
                    if w:
                        points.append([sum(a*p[j] for a,p in zip(w,tri)) for j in range(3)])
                self.assertTrue(points)
                self.assertLess(max(math.dist(anchor,p) for p in points), 1e-10)
                self.assertLessEqual(v[-1][2], 0)

    def test_budget_in_all_detail_controls(self):
        controls = json.loads((ROOT/'docs/evidence/roble-adaptativo/control.json').read_text())
        counts = Counter()
        for name, case in controls['trees'].items():
            if not name.endswith('-c'):
                continue
            wood = case['triangles']['Painted_Bark']
            n = case['groups']
            extra = fold_budget(wood, n)
            self.assertLessEqual(extra, n)
            self.assertLessEqual(wood + 6*n + 2*extra, 12000)
            counts[name.split('-')[0]] += 1
        self.assertEqual(counts, {'maduro':4, 'joven':4, 'centenario':4})
        self.assertEqual(fold_budget(9000,500), 0)
        for bad in [(5000, 300), (9001, 500), (9500, 0), (6000,1001)]:
            with self.assertRaises(ValueError):
                fold_budget(*bad)

    def test_reproducible_variation(self):
        group = dict(id='g', anchor_m=(.5,0,0), parent_t=.9, tier='fina', size_m=(1.,1.,1.))
        parent = dict(id='b', points=[(0,0,0),(1,0,0)])
        def make(seed, folded):
            return list(sprig(group, parent, self.atlas['tiles'], seed, .8, [], curved=True, folded=folded))
        a = make(17, True)
        self.assertEqual(a, make(17, True))
        self.assertNotEqual(a, make(18, True))
        self.assertEqual(len(a), 3)
        self.assertEqual(a[1:], make(17, False)[1:])
        self.assertEqual(len({c['tile'] for c in a}), 3)
        self.assertLess(a[0]['tile'], 4)
