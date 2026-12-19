import asyncio
import importlib.util
import unittest
from validpykit import Validator, Rule, Schema, ValidationError, validate, validate_argument

def email_schema():
    return Schema({"email": [Rule(validate.email, "Invalid email")]})

class ChainTests(unittest.TestCase):
    def test_chain_valid(self):
        self.assertTrue(Validator("a@example.com").required().email().max_length(100).validate().valid)

    def test_multiple_errors(self):
        result = Validator("").required("Missing").email("Bad email").validate()
        self.assertEqual(result.errors, {"value": ["Missing", "Bad email"]})

    def test_types(self):
        self.assertTrue(Validator(42).type_is(int).validate().valid)
        self.assertFalse(Validator(True).type_is(int).validate().valid)

    def test_custom(self):
        self.assertFalse(Validator(3).custom(lambda x: x % 2 == 0, "Even only").validate().valid)

    def test_length_bounds(self):
        self.assertTrue(Validator("abc").min_length(3).max_length(3).validate().valid)
        self.assertFalse(Validator("abcd").max_length(3).validate().valid)
        with self.assertRaises(ValueError):
            Validator("abc").min_length(-1)

    def test_range(self):
        self.assertTrue(Validator("3").number_range(1, 3).validate().valid)
        self.assertFalse(Validator("4").number_range(1, 3).validate().valid)

    def test_regex(self):
        self.assertTrue(Validator("AB").regex("[A-Z]+").validate().valid)

    def test_format_helpers(self):
        self.assertTrue(Validator("9876543210").phone().validate().valid)
        self.assertTrue(Validator("python_dev").username().validate().valid)
        self.assertTrue(Validator("https://example.com").url().validate().valid)

class NestedTests(unittest.TestCase):
    def test_valid(self):
        self.assertTrue(Schema({"user": email_schema()}).validate({"user": {"email": "a@example.com"}}).valid)

    def test_invalid(self):
        self.assertEqual(Schema({"user": email_schema()}).validate({"user": {"email": "bad"}}).errors,
                         {"user.email": ["Invalid email"]})

    def test_missing_object(self):
        self.assertEqual(Schema({"user": email_schema()}).validate({}).errors,
                         {"user": ["Expected an object"]})

    def test_bad_root(self):
        self.assertEqual(email_schema().validate([]).errors, {"$": ["Expected an object"]})

    def test_error_exception(self):
        with self.assertRaises(ValidationError) as ctx:
            email_schema().validate({}).raise_for_errors()
        self.assertEqual(ctx.exception.errors, {"email": ["Invalid email"]})

class DecoratorTests(unittest.TestCase):
    def test_sync(self):
        @validate_argument(email_schema())
        def register(data):
            return data["email"]
        self.assertEqual(register({"email": "a@example.com"}), "a@example.com")
        with self.assertRaises(ValidationError):
            register(data={"email": "bad"})

    def test_async(self):
        @validate_argument(email_schema(), "payload")
        async def register(payload):
            return payload["email"]
        self.assertEqual(asyncio.run(register({"email": "a@example.com"})), "a@example.com")
        with self.assertRaises(ValidationError):
            asyncio.run(register({"email": "bad"}))

    def test_default(self):
        @validate_argument(email_schema())
        def register(data=None):
            return data
        with self.assertRaises(ValidationError):
            register()

    def test_unknown_argument(self):
        with self.assertRaises(ValueError):
            @validate_argument(email_schema())
            def register(other):
                return other

@unittest.skipUnless(importlib.util.find_spec("fastapi") and importlib.util.find_spec("httpx"), "FastAPI and httpx not installed")
class FastAPITests(unittest.TestCase):
    def test_routes(self):
        from fastapi import FastAPI, Depends
        from fastapi.testclient import TestClient
        from validpykit.integrations.fastapi import json_body
        app = FastAPI()
        @app.post("/register")
        async def register(data: dict = Depends(json_body(email_schema()))):
            return {"ok": True}
        with TestClient(app) as client:
            self.assertEqual(client.post("/register", json={"email": "a@example.com"}).status_code, 200)
            invalid = client.post("/register", json={"email": "bad"})
            self.assertEqual(invalid.status_code, 422)
            self.assertEqual(invalid.json()["detail"], {"email": ["Invalid email"]})
            self.assertEqual(client.post("/register", json=[]).status_code, 422)
            self.assertEqual(client.post("/register", content="{").status_code, 422)

@unittest.skipUnless(importlib.util.find_spec("flask"), "Flask not installed")
class FlaskTests(unittest.TestCase):
    def test_routes(self):
        from flask import Flask
        from validpykit.integrations.flask import validate_json
        app = Flask(__name__)
        @app.post("/register")
        @validate_json(email_schema())
        def register():
            return {"ok": True}
        with app.test_client() as client:
            self.assertEqual(client.post("/register", json={"email": "a@example.com"}).status_code, 200)
            invalid = client.post("/register", json={"email": "bad"})
            self.assertEqual(invalid.status_code, 422)
            self.assertEqual(invalid.json["errors"], {"email": ["Invalid email"]})
            self.assertEqual(client.post("/register", json=[]).status_code, 422)
