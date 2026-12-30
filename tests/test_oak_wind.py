"""Contrato de anclaje y flexión, sin Blender ni dependencias de las entregas."""
import math
import struct
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from treegen.oak_wind import ZERO, at, attributes, curve, mix, rings, support, xyz
from treegen.oak_wind_evaluation import read_channels


def branch(order, key, radius=.1):
    return dict(id=key, order=order, sides=3, points=[(0,0,0), (0,0,1), (0,0,3)], radii=[radius]*3)


class WindTests(unittest.TestCase):
    def test_inherit_piecewise_flexion(self):
        knots, trunk = curve(branch(0, 'trunk'), ZERO, 3100, 0)
        self.assertEqual(trunk[0], ZERO)
        self.assertEqual(trunk[-1], (.18, 0, 0, 0, 0, 0, 0))
        join = at(knots, trunk, 2/3)
        self.assertAlmostEqual(join[0], (trunk[1][0]+.18)/2)
        main = curve(branch(1, 'main'), join, 3100, 1)
        self.assertEqual(main[1][0], join)
        self.assertGreater(main[1][-1][1], 0)
        parent = at(*main, .7)
        _, twig = curve(branch(2, 'twig'), parent, 3100, 3)
        self.assertEqual(twig[0], parent)
        self.assertEqual(twig[-1][:4], parent[:4])
        self.assertGreater(twig[-1][4], 0)
        with self.assertRaises(ValueError):
            at(*main, 1.01)

    def test_seed_and_stiffness(self):
        def tip(radius, seed, load):
            return curve(branch(2, 'sample', radius), ZERO, seed, load)[1][-1]
        base = tip(.1, 3100, 2)
        self.assertEqual(base, tip(.1, 3100, 2))
        self.assertNotEqual(base[5:], tip(.1, 3101, 2)[5:])
        self.assertAlmostEqual(base[4], math.hypot(*base[5:]))
        self.assertLess(tip(.3, 3100, 2)[4], base[4])
        self.assertGreater(tip(.1, 3100, 10)[4], base[4])

    def test_root_and_collar_topology(self):
        trunk = branch(0, 'trunk')
        _, values = curve(trunk, ZERO, 3100, 0)
        mesh = dict(sides=3, vertices=[None]*12, roots=dict(level=1, start=6))
        self.assertEqual(rings(mesh, trunk, values), [values[1]]*3 + [values[2]]*3 + [ZERO]*6)
        main = branch(1, 'main')
        _, values = curve(main, values[1], 3100, 2)
        mesh = dict(sides=3, collar=dict(rings=[(.2,.6),(.3,.7),(.4,.8)]))
        weights = rings(mesh, main, values)
        self.assertEqual(len(weights), 15)
        self.assertAlmostEqual(weights[4][1], .3*values[1][1])
        self.assertAlmostEqual(weights[7][1], .7*values[1][1])

    def test_surface_contact(self):
        tri = ((0.,0.,0.), (1.,0.,0.), (0.,1.,0.))
        _, w = support((.25,.5,1e-7), [tri])
        self.assertEqual(w, (.25,.25,.5))
        self.assertEqual(mix(tri,w), (.25,.5,0.))
        with self.assertRaises(ValueError):
            support((.25,.5,.001), [tri])

    def test_sprig_pivots_and_phase(self):
        axis = dict(branch(0, 'trunk'), parent_id=None)
        points = [(x,y,z) for z in (0,1,3) for x,y in ((0,0),(1,0),(0,1))]
        model = dict(version='adaptive-sprigs-0.1.0', structure=dict(branches=[axis]),
                     wood=[dict(vertices=points,sides=3)],
                     groups=[dict(id='g',parent_branch_id='trunk',anchor_m=(.5,0,.5))],
                     foliage=[dict(source_support_id='g',source_branch_id='trunk',plane=i,
                                   vertices=[(x,i+1,z) for x,z in ((0,0),(1,0),(0,1),(1,1))],
                                   uv=[(0,0),(1,0),(0,.242),(1,.242)],root_uv=(.5,.121)) for i in range(3)])
        tri = [xyz(points[i]) for i in (0,1,3)]
        wood, leaves = attributes(model, [tri], 3100)
        self.assertEqual(len({v[7] for v in leaves.values()}), 3)
        for p, data in leaves.items():
            self.assertEqual(data[0], wood[tri[2]][0]/2)
            self.assertEqual(tuple(x-y for x,y in zip(p,data[8:11])), (.5,.5,0.))
            self.assertEqual(data[11], p[1]-.5)
        with self.assertRaises(ValueError):
            attributes(model, [tri], True)
        model['foliage'][0]['plane'] = 1
        with self.assertRaises(ValueError):
            attributes(model, [tri], 3100)

    def test_invalid_binary(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'wind'
            for raw in [b'OW00', b'OW01'+struct.pack('<I',20001),
                        b'OW01'+struct.pack('<I15f',1,math.nan,*([0]*14))]:
                path.write_bytes(raw)
                with self.assertRaises(ValueError):
                    read_channels(path)
