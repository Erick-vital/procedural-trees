"""Pintura C5: geometría C4 exacta y catálogos de recursos cerrados."""
import copy
from pathlib import Path
import unittest
from PIL import Image
from treegen.blueprints import load_blueprint,load_instance,resolve_blueprint,validate_blueprint
from treegen.oak_centenarian_production import prepare,validate_resources
ROOT=Path(__file__).resolve().parents[1]

class CentenarianPaintTests(unittest.TestCase):
    def test_preserves_geometry_and_contacts_for_four_seeds(self):
        new=load_blueprint(ROOT/'blueprints/roble_copa_ancha/3.4.1.json')
        old=load_blueprint(ROOT/'blueprints/roble_copa_ancha/3.4.0.json')
        for seed in range(3100,3104):
            i=load_instance(ROOT/f'presets/blueprints/roble-centenario-pintura/centenario-{seed}.json')
            d=prepare(resolve_blueprint(new,i));i['blueprint_version']='3.4.0';b=prepare(resolve_blueprint(old,i))
            for key in ('wood','foliage','groups','structure','ledger','diagnostics'):
                with self.subTest(seed=seed,key=key):self.assertEqual(d[key],b[key])

    def test_catalog_rejects_mixed_missing_hash_and_external_path(self):
        b=load_blueprint(ROOT/'blueprints/roble_copa_ancha/3.4.1.json')
        old=load_blueprint(ROOT/'blueprints/roble_copa_ancha/3.4.0.json')
        for mutation in ('mixed','missing','hash','path'):
            d=copy.deepcopy(b)
            if mutation=='mixed':d['resources']['source_foliage']=old['resources']['source_foliage']
            if mutation=='missing':d['resources'].pop('templates')
            if mutation=='hash':d['resources']['foliage']['sha256']='0'*64
            if mutation=='path':d['resources']['foliage']['path']='/tmp/foliage.png'
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):validate_blueprint(d)
        validate_resources(old['resources']);validate_resources(b['resources'])

    def test_atlas_alpha_identical_color_changed_and_source_approved(self):
        import hashlib,json
        old=Image.open(ROOT/'assets/roble-pintado/v0.3.0/foliage.png')
        new=Image.open(ROOT/'assets/roble-centenario/v0.1.0/foliage.png')
        self.assertEqual(new.size,(2000,2000));self.assertEqual(new.mode,'RGBA')
        self.assertEqual(old.getchannel('A').tobytes(),new.getchannel('A').tobytes())
        self.assertNotEqual(old.convert('RGB').tobytes(),new.convert('RGB').tobytes())
        self.assertFalse(any(p[3]>=128 and max(p[:3])<12 for p in new.get_flattened_data()))
        accepted=json.loads((ROOT/'docs/evidence/roble-centenario/pintura-01/user-acceptance.json').read_text())
        self.assertEqual(hashlib.sha256((ROOT/'assets/roble-centenario/v0.1.0/source-foliage.png').read_bytes()).hexdigest(),accepted['proposal_sha256'])

if __name__=='__main__':unittest.main()
