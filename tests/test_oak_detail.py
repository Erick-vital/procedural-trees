"""Las ramillas F3 solo sustituyen al follaje en las recetas D y E."""
import copy
import unittest

from treegen.blueprints import ROOT, load_blueprint, load_instance, resolve_blueprint, validate_blueprint
from treegen.oak_adaptive import count_triangles
from treegen.oak_adaptive_production import prepare
from treegen.oak_detail import fit, VERSIONS, REPRESENTATION
from treegen.oak_detail_branch import fold_budget


def case(age, variant):
    request = load_instance(ROOT/f'presets/blueprints/adaptativo/{age}-{variant}.json')
    recipe = load_blueprint(ROOT/'blueprints/roble_copa_ancha'/(request['blueprint_version']+'.json'))
    return recipe, request


class DetailTests(unittest.TestCase):
    def test_references(self):
        for age in ('joven','maduro','centenario'):
            c = resolve_blueprint(*case(age,'detalle'))
            d = resolve_blueprint(*case(age,'ramillas'))
            self.assertEqual(c['source'], d['source'])
            self.assertEqual(c['blueprint_version'], VERSIONS[d['blueprint_version']])
            self.assertEqual(d['canopy_spec']['representation'], REPRESENTATION)
            self.assertNotIn('detail_layout', c['resources'])
            self.assertEqual(d['resources']['bark'], c['resources']['bark'])
            self.assertNotEqual(d['resources']['foliage'], c['resources']['foliage'])

    def test_optimized_contract(self):
        for age in ('joven','maduro','centenario'):
            b = resolve_blueprint(*case(age, 'optimizado'))
            d = resolve_blueprint(*case(age, 'ramillas'))
            recipe, request = case(age, 'ramillas-optimizadas')
            e = resolve_blueprint(recipe, request)
            self.assertEqual(e['source'], b['source'])
            self.assertEqual(e['resources'], d['resources'])
            self.assertEqual(e['limits']['triangles'], 6999)
            self.assertEqual(VERSIONS[e['blueprint_version']], b['blueprint_version'])
            with self.assertRaises(ValueError):
                validate_blueprint(dict(recipe, limits=d['limits']))
            with self.assertRaises(ValueError):
                validate_blueprint(dict(recipe, components=b['blueprint_definition']['components']))

    def test_optimized_folds(self):
        self.assertEqual(fold_budget(5052, 307, limit=6999), 52)
        self.assertEqual(fold_budget(6993, 1, limit=6999), 0)
        self.assertEqual(fold_budget(6992, 1, limit=6999), 0)
        self.assertEqual(fold_budget(6991, 1, limit=6999), 1)
        for limit in (6999, 7000, 12000, True):
            with self.assertRaises(ValueError):
                fold_budget(6994, 1, limit=limit)

    def test_optimized_crown(self):
        base = prepare(resolve_blueprint(*case('joven','optimizado')))
        tree = prepare(resolve_blueprint(*case('joven','ramillas-optimizadas')))
        self.assertEqual(base['wood'], tree['wood'])
        self.assertEqual(base['groups'], tree['groups'])
        self.assertEqual(base['structure'], tree['structure'])
        ledger = tree['ledger']
        self.assertEqual(ledger['folds'], 26)
        self.assertEqual(count_triangles(tree['wood'] + tree['foliage']), 6998)
        self.assertEqual(len(tree['foliage']), 3 * len(tree['groups']))
        self.assertEqual(sum(len(c['polygons']) == 4 for c in tree['foliage']), ledger['folds'])
        self.assertEqual({c['tile'] for c in tree['foliage']}, set(range(16)))

    def test_cannot_mix_with_previous_recipes(self):
        d, _ = case('maduro', 'ramillas')
        for name in ('detalle','optimizado'):
            old, _ = case('maduro', name)
            for key in ('resources','components'):
                with self.assertRaises(ValueError):
                    validate_blueprint(dict(d, **{key:old[key]}))
                with self.assertRaises(ValueError):
                    validate_blueprint(dict(old, **{key:d[key]}))
        for asset in ('bark','foliage','detail_layout'):
            bad = copy.deepcopy(d)
            bad['resources'][asset]['sha256'] = '0'*64
            with self.assertRaises(ValueError):
                validate_blueprint(bad)

    def test_floor_and_crotch(self):
        face = dict(vertices=[(2,0,1),(2,1,0),(0,1,-1)], polygons=[[0,1,2]])
        core = dict(maximum_protected_z_m=1.1, radius_m=1.2)
        factor = fit(face, (2,0,1), 5, core)
        self.assertLess(factor,.5)
        self.assertEqual(face['vertices'][0], (2,0,1))
        self.assertTrue(all(p[2]>=0 and p[0]>=1.2 for p in face['vertices']))

    def test_crown(self):
        d = prepare(resolve_blueprint(*case('joven','ramillas')))
        leaves, ledger = d['foliage'], d['ledger']
        n = len(d['groups'])
        wood = count_triangles(d['wood'])
        folds = fold_budget(wood, n)
        self.assertEqual(folds, ledger['folds'])
        self.assertEqual(3*n, len(leaves))
        self.assertEqual(6*n+2*folds, count_triangles(leaves))
        self.assertEqual(wood+count_triangles(leaves), ledger['tree_projected_triangles'])
        self.assertEqual({c['tile'] for c in leaves}, set(range(16)))
        self.assertTrue(all(0 <= v[2] <= 5*1.19 for c in leaves for v in c['vertices']))
        self.assertEqual({(c['source_support_id'], c['plane']) for c in leaves},
                         {(g['id'], i) for g in d['groups'] for i in range(3)})
