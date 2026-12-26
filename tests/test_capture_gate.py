import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('capture_gate', Path(__file__).resolve().parents[1] / 'conformance/capture_gate.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class GateTests(unittest.TestCase):
    def test_all_source_formats_preserve_required_fields(self):
        common = dict(scanner='scanner', package='package', installed='1', reason='reason')
        for key, row in [('blockingRecords', dict(common, id='ID', decision='block')),
                         ('findings', dict(common, vulnerability='ID', decision='block')),
                         ('findings', dict(common, id='ID', state='blocked'))]:
            self.assertEqual(module.findings({key: [row]}), [dict(common, id='ID')])
        self.assertEqual(module.findings({'findings': [dict(common, id='ID', state='deferred')]}), [])
