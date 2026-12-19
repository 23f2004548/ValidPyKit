import tempfile
import unittest
from pathlib import Path
from validpykit import (validate as v, Rule, Schema, Field, CrossRule, ListSchema,
                     validate_json_file, validate_csv_file)

CASES = [
    ("boolean", True, 1, ()),
    ("string", "hello", 1, ()),
    ("list_type", [], (), ()),
    ("dictionary", {}, [], ()),
    ("tuple_type", (), [], ()),
    ("null", None, "", ()),
    ("positive", "0.01", 0, ()),
    ("negative", -1, False, ()),
    ("even", 4, 3, ()),
    ("odd", -3, 4, ()),
    ("digits", "123", "١٢٣", ()),
    ("lowercase", "abc", "Abc", ()),
    ("uppercase", "ABC", "Abc", ()),
    ("ascii_text", "abc", "é", ()),
    ("starts_with", "abc", "xyz", ("a",)),
    ("ends_with", "abc", "xyz", ("c",)),
    ("contains", "abc", "xyz", ("b",)),
    ("slug", "hello-world", "hello--world", ()),
    ("hexadecimal", "A0f", "AG", ()),
    ("binary", "0101", "012", ()),
    ("octal", "701", "8", ()),
    ("time", "23:59:59", "24:00", ()),
    ("iso_datetime", "2024-02-29T12:30:00Z", "2025-02-29T12:30:00", ()),
    ("ip", "::1", "999.0.0.1", ()),
    ("port", "65535", "65536", ()),
    ("mac_address", "01:23:45:67:89:ab", "01:23-45:67:89:ab", ()),
    ("domain", "example.com", "-example.com", ()),
    ("json_text", '{"a":1}', "NaN", ()),
    ("one_of", "red", "blue", (["red", "green"],)),
    ("unique", [1, 2], [1, 1], ()),
    ("all_items", [1, 2], [1, "x"], (lambda x: type(x) is int,)),
    ("has_keys", {"a": None}, {}, (["a"],)),
]

class NewValidatorTests(unittest.TestCase):
    def test_unique_objects(self):
        self.assertTrue(v.unique([{"a": 1}, {"a": 2}]))
        self.assertFalse(v.unique([{"a": 1}, {"a": 1}]))

    def test_precise_range(self):
        self.assertFalse(v.number_range("9007199254740993", 0, 9007199254740992))

def create_test(name, good, bad, args):
    def test(self):
        fn = getattr(v, name)
        self.assertIs(fn(good, *args), True)
        self.assertIs(fn(bad, *args), False)
    return test

for case in CASES:
    setattr(NewValidatorTests, "test_" + case[0], create_test(*case))

class SchemaTests(unittest.TestCase):
    def setUp(self):
        self.rules = [Rule(v.email, "Invalid email")]

    def test_optional_nullable(self):
        schema = Schema({"email": Field(self.rules, optional=True, nullable=True)})
        for data in [{}, {"email": None}, {"email": "a@example.com"}]:
            self.assertTrue(schema.validate(data).valid)
        self.assertFalse(schema.validate({"email": "bad"}).valid)

    def test_optional_not_nullable(self):
        schema = Schema({"email": Field(self.rules, optional=True)})
        self.assertTrue(schema.validate({}).valid)
        self.assertFalse(schema.validate({"email": None}).valid)

    def test_nullable_not_optional(self):
        schema = Schema({"email": Field(self.rules, nullable=True)})
        self.assertFalse(schema.validate({}).valid)
        self.assertTrue(schema.validate({"email": None}).valid)

    def test_nested_array(self):
        schema = Schema({"users": ListSchema(Schema({"email": self.rules}), minimum=1)})
        self.assertEqual(schema.validate({"users": [{"email": "bad"}]}).errors,
                         {"users[0].email": ["Invalid email"]})
        self.assertFalse(schema.validate({"users": []}).valid)
        self.assertTrue(schema.validate({"users": [{"email": "a@example.com"}]}).valid)

    def test_root_array(self):
        schema = ListSchema([Rule(v.integer, "Not integer")])
        self.assertEqual(schema.validate(["bad"]).errors, {"[0]": ["Not integer"]})
        self.assertFalse(schema.validate({}).valid)

    def test_cross(self):
        schema = Schema({"a": [Rule(v.required, "Required")], "b": [Rule(v.required, "Required")]},
                        cross_rules=[CrossRule(lambda d: d["a"] == d["b"], "Must match")])
        self.assertTrue(schema.validate({"a": 1, "b": 1}).valid)
        self.assertEqual(schema.validate({"a": 1, "b": 2}).errors, {"$": ["Must match"]})
        self.assertEqual(schema.validate({}).errors, {"a": ["Required"], "b": ["Required"]})

    def test_extra(self):
        self.assertEqual(Schema({}, allow_extra=False).validate({"x": 1}).errors, {"$": ["Unexpected fields"]})

    def test_bad_bounds(self):
        with self.assertRaises(ValueError):
            ListSchema([], minimum=2, maximum=1)

    def test_bad_path(self):
        with self.assertRaises(ValueError):
            Schema({"x[0]": self.rules})

    def test_file_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "sample.json"
            schema = Schema({"email": self.rules})
            p.write_text('{"email":"a@example.com"}')
            self.assertTrue(validate_json_file(p, schema).valid)
            p.write_text('{"email":"bad"}')
            self.assertEqual(validate_json_file(p, schema).errors, {"email": ["Invalid email"]})
            p.write_text('NaN')
            self.assertFalse(validate_json_file(p, schema).valid)

    def test_file_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "sample.csv"
            schema = Schema({"email": self.rules})
            p.write_text("email\na@example.com\n")
            self.assertTrue(validate_csv_file(p, schema).valid)
            p.write_text("email\nbad\n")
            self.assertEqual(validate_csv_file(p, schema).errors, {"row[1].email": ["Invalid email"]})
            p.write_text("email,email\n")
            self.assertFalse(validate_csv_file(p, schema).valid)
            p.write_text("email\na,b\n")
            self.assertFalse(validate_csv_file(p, schema).valid)
