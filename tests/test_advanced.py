import unittest
from validpykit import validate as v, Schema, Rule

class AdvancedTests(unittest.TestCase):
    def test_indian_phone(self):
        self.assertTrue(v.indian_phone('+919876543210'))
        self.assertFalse(v.indian_phone('1234567890'))
    def test_pin(self):
        self.assertTrue(v.pin_code('800001'))
        self.assertFalse(v.pin_code('000001'))
    def test_username(self):
        self.assertTrue(v.username('python_dev'))
        self.assertFalse(v.username('a b'))
    def test_extension(self):
        self.assertTrue(v.file_extension('x.PNG', ['png']))
        self.assertFalse(v.file_extension('x.png.exe', ['png']))
    def test_length(self):
        self.assertTrue(v.length('abc', 3, 3))
        self.assertFalse(v.length(None))
    def test_range(self):
        self.assertTrue(v.number_range('25', 18, 60))
        self.assertFalse(v.number_range(True, 0, 2))
    def test_regex(self):
        self.assertTrue(v.regex('ABC', r'[A-Z]+'))
        self.assertFalse(v.regex('ABC1', r'[A-Z]+'))
    def test_required(self):
        self.assertTrue(v.required(0))
        self.assertFalse(v.required('  '))
    def test_uuid(self):
        self.assertTrue(v.uuid('12345678-1234-1234-1234-123456789abc'))
        self.assertFalse(v.uuid('bad'))
    def test_color(self):
        self.assertTrue(v.hex_color('#FF5733'))
        self.assertFalse(v.hex_color('#GGG'))
    def test_schema(self):
        s = Schema({'email': [Rule(v.email, 'Invalid email')], 'age': [Rule(lambda x: v.number_range(x, 18, 60), 'Invalid age')]})
        self.assertTrue(s.validate({'email':'a@example.com','age':25}).valid)
        self.assertEqual(s.validate({'age':10}).errors, {'email':['Invalid email'],'age':['Invalid age']})
