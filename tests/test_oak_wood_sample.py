"""Pintura M1 y selección de la muestra sin utilizar archivos de producción."""
from copy import deepcopy
import unittest

try:
    import numpy as np
except ImportError:
    np = None
else:
    from treegen.oak_bark_paint import STYLES, paint
from treegen.oak_wood_sample import fork


@unittest.skipIf(np is None, 'Instalar requirements-madera.txt para probar el generador de pintura')
class PaintTests(unittest.TestCase):
    def test_seed_and_styles(self):
        samples = [paint(name, 2718, 192) for name in STYLES]
        self.assertEqual(len({a.tobytes() for a in samples}), 3)
        for name, a in zip(STYLES, samples):
            self.assertEqual(a.shape, (192, 192, 3))
            self.assertEqual(a.dtype, np.uint8)
            self.assertTrue(np.array_equal(a, paint(name, 2718, 192)))
            self.assertFalse(np.array_equal(a, paint(name, 2719, 192)))

    def test_tiling(self):
        for name in STYLES:
            image = paint(name, 2718, 384).astype(float)
            for axis in (0,1):
                delta = abs(image-np.roll(image, 1, axis=axis)).mean(axis=(1-axis,2))
                self.assertLess(delta[0], 1.7*delta[1:].mean(), name)

    def test_bad_inputs(self):
        for args in [('b', 0), ('miel', True), ('siena', -1), ('bosque', 2**31-1),
                     ('miel', 1, 127), ('miel', 1, 1255), ('miel', 1, 200.5)]:
            with self.assertRaises(ValueError):
                paint(*args)


class ForkTests(unittest.TestCase):
    def setUp(self):
        ids = [('trunk',None), ('p:0','trunk'), ('p:1','trunk'), ('p:10','trunk'),
               ('other','p:10'), ('child','p:0')]
        branches = [dict(id=i, parent_id=p) for i,p in ids]
        wood = [dict(polygons=[[0,1,2]]) for _ in ids]
        wood[0]['roots'] = {}
        groups = [dict(id='g'+k, parent_branch_id=k) for k in ('other', 'child')]
        cards = [dict(source_support_id=g['id'], source_branch_id=g['parent_branch_id'],
                      polygons=[[0,1,2]]) for _ in range(3) for g in groups]
        self.model = dict(structure=dict(branches=branches), wood=wood, groups=groups, foliage=cards)

    def test_parent_selection_and_interleaved_cards(self):
        original = deepcopy(self.model)
        sample = fork(self.model)
        self.assertEqual(original, self.model)
        self.assertEqual([b['id'] for b in sample['branches']], ['trunk','p:0','p:1','child'])
        self.assertEqual(sample['foliage'], self.model['foliage'][1::2])
        self.assertEqual(len(sample['wood']), 4)

    def test_incomplete_or_over_budget(self):
        with self.assertRaises(ValueError):
            fork(dict(self.model, foliage=self.model['foliage'][:-1]))
        self.model['wood'][0]['polygons'] *= 7000
        with self.assertRaises(ValueError):
            fork(self.model)

    def test_detached_support(self):
        self.model['foliage'][1]['source_branch_id'] = 'other'
        with self.assertRaises(ValueError):
            fork(self.model)
