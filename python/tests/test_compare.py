import unittest
from nbtk.compare import compare

class CompareTests(unittest.TestCase):
    def test_increase(self):
        self.assertEqual(compare({'a': 1}, {'a': 3})['changes'][0]['delta'], 2)
    def test_decrease(self):
        self.assertEqual(compare({'a': 3}, {'a': 1})['changes'][0]['delta'], -2)
    def test_nested(self):
        self.assertEqual(compare({'a': {'b': 1}}, {'a': {'b': 2}})['changes'][0]['path'], ['a','b'])
    def test_equal(self):
        self.assertEqual(compare({'a': 1}, {'a': 1})['changes'], [])
    def test_bool(self):
        self.assertEqual(compare({'a': True}, {'a': False})['changes'], [])
    def test_missing(self):
        self.assertEqual(compare({'a': 1}, {'b': 2})['changes'], [])
