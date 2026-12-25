import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from clevergirl.sources import lookup, directory
from clevergirl.__main__ import export

class Tests(unittest.TestCase):
    def test_domain(self):
        self.assertEqual(directory('domain','Example.Org'),('dns','org'))
        with self.assertRaises(ValueError): directory('domain','https://example.org')

    def test_ip(self):
        data = {'services':[[['1.0.0.0/8'],['a']],[['1.1.0.0/16'],['b']]]}
        with patch('clevergirl.sources.fetch',return_value=data):
            self.assertEqual(lookup('ip','1.1.1.1')[1][0]['registry service'],'b')

    def test_asn(self):
        with patch('clevergirl.sources.fetch',return_value={'services':[[['10-20'],['a']]]}):
            self.assertFalse(lookup('asn','AS21')[1])
            self.assertTrue(lookup('asn','AS20')[1])

    def test_export(self):
        with TemporaryDirectory() as folder:
            for ext in ['pdf','json','html','csv']:
                file = Path(folder)/('test.'+ext)
                export({'query':'Example','results':[]},file)
                self.assertTrue(file.stat().st_size)
                with self.assertRaises(FileExistsError): export({},file)
