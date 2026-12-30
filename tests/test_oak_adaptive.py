"""La excepción C no afecta a los perfiles históricos ni a B."""
import copy
import math
import unittest

from treegen.blueprints import ROOT, load_blueprint, load_instance, resolve_blueprint, validate_blueprint
from treegen.language import dependencies
from treegen.oak_adaptive import bend, deflection, sky, vigor, count_triangles
from treegen.oak_adaptive_production import prepare, source_path


def case(age,quality):
    instance = load_instance(ROOT/f'presets/blueprints/adaptativo/{age}-{quality}.json')
    recipe = load_blueprint(ROOT/'blueprints/roble_copa_ancha'/f"{instance['blueprint_version']}.json")
    return recipe,instance


class AdaptiveTests(unittest.TestCase):
    def test_sky_and_free_space(self):
        p = (0,0,1)
        self.assertEqual(sky(p,[],10),(1,1))
        space,light = sky(p,[(0,0,1.4)],10)
        self.assertLess(space,.2)
        self.assertLess(light,1)
        self.assertEqual(sky(p,[(0,0,.6)],10)[1],1)
        self.assertLess(sky(p,[(0,0,1.3),(0,0,1.4)],10)[1],light)

    def test_vigor(self):
        self.assertGreater(vigor((1,0,0),0),vigor((-1,0,0),0))
        self.assertGreater(vigor((-1,0,0),math.pi),vigor((1,0,0),math.pi))

    def test_gravity(self):
        sag = deflection(2,.05,5,.4)
        for other in [(2,.05,4,.4),(1,.05,5,.4),(2,.1,5,.4),(2,.05,5,.2)]:
            self.assertLess(deflection(*other),sag)
        path = [(i/5,0,1) for i in range(11)]
        curve = bend(path,(0,0,0),sag,1.)
        self.assertEqual(curve[0],path[0])
        self.assertLess(curve[5][2],curve[2][2])
        self.assertGreater(curve[-1][2],curve[-2][2])

    def test_locked_budget(self):
        for age in ('joven','maduro','centenario'):
            for quality,limit in [('optimizado',6999),('detalle',12000)]:
                recipe,instance = case(age,quality)
                resolved = resolve_blueprint(recipe,instance)
                self.assertEqual(resolved['limits']['triangles'],limit)
                self.assertEqual(resolved['source']['limits']['triangles'],6999)
                self.assertIn(str(source_path(recipe).relative_to(ROOT)),dependencies(recipe))
                for wrong in (6999,10000,12000,12500):
                    if wrong != limit:
                        broken = copy.deepcopy(recipe)
                        broken['limits']['triangles'] = wrong
                        with self.assertRaises(ValueError):
                            validate_blueprint(broken)
                with self.assertRaises(ValueError):
                    resolve_blueprint(recipe,dict(instance,overrides={'canopy':{'quality':'detalle'}}))

    def test_cross_age_and_historical_limits(self):
        recipe,_ = case('joven','detalle')
        recipe['parameters']['base']['source_version'] = '3.23.0'
        with self.assertRaises(ValueError):
            validate_blueprint(recipe)
        for age in ('joven','maduro','centenario'):
            old = load_blueprint(source_path(case(age,'detalle')[0]))
            old['limits']['triangles'] = 12000
            with self.assertRaises(ValueError):
                validate_blueprint(old)

    def test_bud_after_simplification(self):
        from treegen.oak_growth import sample
        recipe,instance = case('centenario','optimizado')
        instance['seeds']['base'] = 0
        data = prepare(resolve_blueprint(recipe,instance))
        index = {b['id']:b for b in data['structure']['branches']}
        self.assertEqual(len(index['p:0/0/1']['points']),4)
        for b in index.values():
            if b['order']>=2:
                root = sample(index[b['parent_id']]['points'], b['parent_t'])[0]
                self.assertLess(math.dist(root,b['points'][0]),1e-7)

    def test_geometry(self):
        for quality in ('optimizado','detalle'):
            r = resolve_blueprint(*case('joven',quality))
            data = prepare(r)
            ledger = data['ledger']
            actual = count_triangles(data['wood']+data['foliage'])
            self.assertEqual(actual,ledger['tree_projected_triangles'])
            self.assertGreaterEqual(actual,r['budget_upper_bound']['triangles_min'])
            self.assertLessEqual(actual,r['limits']['triangles'])
            self.assertEqual(set(ledger['tiers']),{'grande','media','fina'})
            self.assertGreater(ledger['shoots'],0)
            self.assertEqual(len(data['foliage']),3*len(data['groups']))
            self.assertGreaterEqual(min(p[2] for m in data['foliage'] for p in m['vertices']),0)
            supports = {g['parent_branch_id'] for g in data['groups']}
            for b in data['structure']['branches']:
                if b.get('role')=='adaptive-shoot':
                    self.assertIn(b['id'],supports)
            if quality=='optimizado':
                trunk = data['wood'][0]
            else:
                self.assertEqual(data['wood'][0],trunk)
                self.assertGreater(ledger['refined_axes'],0)
