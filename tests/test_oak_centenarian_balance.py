"""C6: fatiga menor con madera, centro, pintura y presupuesto conservados."""
import copy
from pathlib import Path
import unittest
from treegen.blueprints import load_blueprint,load_instance,resolve_blueprint,validate_blueprint
from treegen.oak_centenarian_production import prepare
ROOT=Path(__file__).resolve().parents[1]

class CentenarianBalanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.new=load_blueprint(ROOT/'blueprints/roble_copa_ancha/3.5.0.json')
        cls.old=load_blueprint(ROOT/'blueprints/roble_copa_ancha/3.4.1.json')
        cls.instances={s:load_instance(ROOT/f'presets/blueprints/roble-centenario-equilibrado/centenario-{s}.json') for s in range(3100,3104)}
        cls.r={s:resolve_blueprint(cls.new,i) for s,i in cls.instances.items()}
        cls.d={s:prepare(r) for s,r in cls.r.items()}
        cls.b={s:prepare(resolve_blueprint(cls.old,{**i,'blueprint_version':'3.4.1'})) for s,i in cls.instances.items()}

    def test_preserves_wood_center_paint_and_budgets(self):
        self.assertEqual(self.new['resources'],self.old['resources'])
        self.assertEqual(self.new['appearance'],self.old['appearance'])
        for s,d in self.d.items():
            b=self.b[s]
            self.assertEqual(d['wood'],b['wood']);self.assertEqual(d['structure'],b['structure'])
            self.assertEqual([g for g in d['groups'] if g['role']=='central-upper'],[g for g in b['groups'] if g['role']=='central-upper'])
            self.assertEqual(d['foliage'][-162:],b['foliage'][-162:])
            self.assertEqual(len(d['groups']),264);self.assertEqual(len(d['foliage']),792)
            self.assertEqual(d['ledger']['tree_projected_triangles'],b['ledger']['tree_projected_triangles'])
            self.assertLessEqual(d['ledger']['tree_projected_triangles'],6999)
            self.assertEqual(self.r[s]['budget_upper_bound']['triangles_max'],6999)
            self.assertLessEqual(max(d['ledger']['axis_quotas'].values()),12)

    def test_weaker_contrast_with_terminal_coverage(self):
        patterns=set()
        for s,d in self.d.items():
            b=self.b[s];weak=d['diagnostics']['fatigued_arms'];patterns.add(tuple(weak))
            self.assertEqual(weak,b['diagnostics']['fatigued_arms'])
            self.assertEqual(d['diagnostics']['active_arms'],b['diagnostics']['active_arms'])
            branches={x['id']:x for x in d['structure']['branches']}
            for bid in weak:
                old=[g for g in b['groups'] if g['sector_id']==bid];new=[g for g in d['groups'] if g['sector_id']==bid]
                self.assertGreaterEqual(len(new),3*len(old))
                self.assertTrue(any(g['parent_t']>.84 for g in new))
                self.assertTrue(any(branches[g['parent_branch_id']]['order']==4 for g in new))
                self.assertGreater(sum(max(g['size_m']) for g in new)/len(new),sum(max(g['size_m']) for g in old)/len(old))
            for bid in d['diagnostics']['active_arms']:
                self.assertLess(d['ledger']['primary_quotas'][bid],b['ledger']['primary_quotas'][bid])
            self.assertEqual(sum(d['ledger']['primary_quotas'].values()),210)
        self.assertGreater(len(patterns),1)

    def test_determinism_seeds_strict_contract_and_historical_route(self):
        r=copy.deepcopy(self.r[3100]);self.assertEqual(prepare(r),self.d[3100]);self.assertEqual(r,self.r[3100])
        i=copy.deepcopy(self.instances[3100]);i['seeds']['canopy']=18
        changed=prepare(resolve_blueprint(self.new,i));self.assertEqual(changed['wood'],self.d[3100]['wood']);self.assertNotEqual(changed['groups'],self.d[3100]['groups'])
        for key,value in [('distribution','oak-centenarian-groups@0.2.0'),('representation','oak-centenarian-crossed@0.2.0'),('base','oak-growth-centenarian@0.5.0')]:
            b=copy.deepcopy(self.new);b['components'][key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):validate_blueprint(b)
        r['canopy_spec']['tree_groups']=265
        with self.assertRaises(ValueError):prepare(r)
        from treegen.oak_centenarian_balance import validate_canopy
        with self.assertRaises(ValueError):validate_canopy({**self.r[3100]['canopy_spec'],'version':'oak-centenarian-canopy-0.2.0'})

if __name__=='__main__':unittest.main()
