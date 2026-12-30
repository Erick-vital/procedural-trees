"""Contratos de reproducción, fallos de lote y muestras de vegetación."""
import json
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from treegen.blueprints import ROOT, load_blueprint, load_instance, validate_blueprint
from treegen.catalog import CONTRACTS
from treegen.grass_sample import atlas_regions, build, placements
from treegen.language import prepare_plan, execute_plan, load_plan, reuse
from treegen.preflight import inspect


class ConsolidationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)
        self.recipe = load_blueprint(ROOT / 'blueprints/roble_copa_ancha/3.7.0.json')
        self.doc = json.loads((ROOT / 'configs/language/consolidacion-centenario.json').read_text())
        self.plan = self.path / 'plan'

    def test_catalog_and_component_pairs(self):
        for entry in CONTRACTS.values():
            self.assertTrue((ROOT / 'blender' / (entry.adapter + '.py')).is_file())
            for kind in ('blueprint', 'instance'):
                self.assertTrue((ROOT / 'schemas' / entry.schema(kind)).is_file())
        for version, old in [('3.7.0','3.5.0'), ('3.6.0','3.0.0')]:
            b = load_blueprint(ROOT / f'blueprints/roble_copa_ancha/{version}.json')
            b['components']['base'] = load_blueprint(ROOT / f'blueprints/roble_copa_ancha/{old}.json')['components']['base']
            with self.assertRaises(ValueError):
                validate_blueprint(b)

    def test_rejected_cases_are_all_diagnosed(self):
        with patch('treegen.language.subprocess.run') as process:
            process.return_value.returncode = 0
            process.return_value.stdout = '{"error":"suelo"}'
            with self.assertRaisesRegex(ValueError, 'centenario-3100.*centenario-24'):
                prepare_plan(self.recipe, self.doc, self.plan)
            self.assertEqual(process.call_count, 4)
        self.assertEqual(len(json.loads((self.plan / 'diagnostics.json').read_text())), 4)
        with self.assertRaises(ValueError):
            load_plan(self.plan)

    def test_preset_drift_and_diagnostic_drift(self):
        self.doc['cases'] = self.doc['cases'][:1]
        with patch('treegen.language.subprocess.run') as process:
            process.return_value.returncode = 0
            process.return_value.stdout = '{"geometry":"x","triangles":6102}'
            report = prepare_plan(self.recipe, self.doc, self.plan)
        path = self.recipe['parameters']['base']['preset']
        changed = dict(report['dependencies_sha256'])
        self.assertIn(path, changed)
        changed[path] = 'changed'
        with patch('treegen.language.dependencies', return_value=changed):
            with self.assertRaisesRegex(ValueError, 'Dependencias'):
                load_plan(self.plan)
        (self.plan / 'diagnostics.json').write_text('{}')
        with self.assertRaisesRegex(ValueError, 'Diagnóstico'):
            load_plan(self.plan)

    def test_resume_only_verified_successes(self):
        recipe = load_blueprint(ROOT / 'blueprints/roble_copa_ancha/2.2.0.json')
        doc = json.loads((ROOT / 'configs/language/f4-responses-v1.json').read_text())
        doc['cases'] = doc['cases'][:2]
        prepare_plan(recipe, doc, self.plan)
        batch = self.path / 'batch'
        success = dict(metrics={'triangles':5000,'triangles_by_material':{'wood':5000}},glb_sha256='ok')
        with patch('treegen.language.execute_blueprint', side_effect=[success, RuntimeError('stop')]):
            with self.assertRaises(RuntimeError):
                execute_plan(self.plan, batch)
        before = (batch/'batch.json').read_bytes()
        with patch('treegen.language.reuse', return_value=success) as reuse, patch(
                'treegen.language.execute_blueprint', return_value=success) as generate:
            report = execute_plan(self.plan, self.path/'resume', resume_from=batch)
            self.assertEqual((reuse.call_count, generate.call_count), (1,1))
            self.assertEqual(report['status'],'completed')
        self.assertEqual((batch/'batch.json').read_bytes(), before)

    def test_resume_copies_intermediate_rf3(self):
        previous = self.path / 'previous'
        target = self.path / 'resume'
        reference = previous / 'reference'
        reference.mkdir(parents=True)
        row = dict(resolved_sha256='tree', instance={'schema_version': '1.4'})
        manifest = dict(resolved_blueprint=row, files_sha256={'tree.glb': 'hash'})
        (previous / 'manifest.json').write_text(json.dumps(manifest))
        (previous / 'tree.glb').write_bytes(b'export')
        (reference / 'manifest.json').write_text('{}')
        (reference / 'tree.glb').write_bytes(b'reference')
        with patch('treegen.language.validate_result') as validate:
            reuse(previous, target, row, False)
            self.assertEqual([c.args[0] for c in validate.call_args_list], [previous, target])
        for relative in ('tree.glb', 'manifest.json', 'reference/manifest.json', 'reference/tree.glb'):
            self.assertEqual((previous / relative).read_bytes(), (target / relative).read_bytes())

    def test_ground_and_reserve(self):
        instance = load_instance(ROOT / 'presets/blueprints/consolidacion/centenario.json')
        for seed in (6,24):
            instance['seeds']['base'] = seed
            self.assertLessEqual(inspect(self.recipe, instance)['triangles'],6999)

    def test_painted_profiles(self):
        for folder, count in [('pino-pintado-laminas', 4554), ('sauce-revision', 6694),
                              ('abedul-pintado', 6278)]:
            instance = load_instance(ROOT / f'presets/blueprints/{folder}/pilot.json')
            recipe = load_blueprint(ROOT / 'blueprints' / instance['blueprint_id']
                                    / (instance['blueprint_version']+'.json'))
            self.assertEqual(inspect(recipe, instance)['triangles'], count)

    def test_mature_upper_and_lower_limits(self):
        instance = load_instance(ROOT / 'presets/blueprints/consolidacion/maduro.json')
        recipe = load_blueprint(ROOT / 'blueprints/roble_copa_ancha/3.6.0.json')
        for seed in (22,25):
            instance['seeds']['base'] = seed
            self.assertLessEqual(inspect(recipe, instance)['triangles'],6999)

    def test_historical_three_materials_excluded_from_f4(self):
        recipe = load_blueprint(ROOT / 'blueprints/roble_copa_ancha/1.0.0.json')
        self.doc['cases'] = self.doc['cases'][:1]
        self.doc['cases'][0]['proposal']['profile'] = recipe['default_profile']
        self.doc['cases'][0]['seeds'].pop('paint')
        with self.assertRaisesRegex(ValueError, 'tres materiales'):
            prepare_plan(recipe, self.doc, self.plan)

    def test_patch_spacing_and_geometry(self):
        c = json.loads((ROOT/'configs/grass/sample-v1.json').read_text())
        points = placements(c)
        self.assertEqual(points, placements(c))
        self.assertEqual(len(points), 96)
        self.assertGreaterEqual(min(math.hypot(a['x']-b['x'],a['z']-b['z'])
            for i,a in enumerate(points) for b in points[:i]),.32)
        with self.assertRaises(ValueError):
            placements(dict(c,patch_radius_m=1,patch_count=128))
        regions = atlas_regions(ROOT/c['texture'])
        for seed in c['seeds']:
            data = build(seed, regions, spread=True)
            self.assertEqual(data['triangles'],12)
            self.assertNotEqual(data['panels'],build(seed,regions)['panels'])
