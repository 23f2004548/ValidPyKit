import importlib.util
import tempfile
import unittest
from pathlib import Path
from validpykit import Schema, Rule, validate as v, validate_csv_file

class ReleaseTests(unittest.TestCase):
    def test_url_reject_ambiguous(self):
        for value in ["https://example.com:", "https://example.com\\@other.example", "https://example.com/\x7f"]:
            self.assertFalse(v.url(value))

    def test_json_constants(self):
        for token in ["NaN", "Infinity", "-Infinity", '{"x":NaN}']:
            self.assertFalse(v.json_text(token))
        self.assertTrue(v.json_text('{"x":null}'))

    def test_csv_schema_headers(self):
        schema = Schema({"email": [Rule(v.email, "Invalid email")]}, allow_extra=False)
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / "users.csv"
            p.write_text("name\n")
            self.assertFalse(validate_csv_file(p, schema).valid)
            p.write_text("email,extra\n")
            self.assertFalse(validate_csv_file(p, schema).valid)
            p.write_text("email\n")
            self.assertTrue(validate_csv_file(p, schema).valid)

    def test_public_api(self):
        self.assertEqual(len(v.__all__), 54)
        self.assertEqual(len(set(v.__all__)), 54)
        for name in v.__all__:
            self.assertTrue(callable(getattr(v, name)))

    @unittest.skipUnless(importlib.util.find_spec("fastapi") and importlib.util.find_spec("httpx"), "FastAPI not installed")
    def test_fastapi_reject_nonstandard_json(self):
        from fastapi import FastAPI, Depends
        from fastapi.testclient import TestClient
        from validpykit.integrations.fastapi import json_body
        app = FastAPI()
        @app.post("/")
        async def route(data: dict = Depends(json_body(Schema({})))):
            return {"ok": True}
        with TestClient(app) as client:
            self.assertEqual(client.post("/", content='{"x":NaN}').status_code, 422)

class CLIDirectTests(unittest.TestCase):
    def test_cli_branches(self):
        from validpykit.cli import main
        from contextlib import redirect_stdout, redirect_stderr
        from io import StringIO
        with tempfile.TemporaryDirectory() as directory, redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            p = Path(directory) / "sample.json"
            p.write_text('{"a":1}')
            for args in [
                ["email", "a@example.com"],
                ["check", str(p)],
                ["ip", "::1"],
                ["length", "abc", "--minimum", "3"],
                ["number_range", "3", "--minimum", "1", "--maximum", "3"],
                ["regex", "abc", "--pattern", "[a-z]+"],
                ["file_extension", "photo.png", "--allowed", "png"],
            ]:
                self.assertEqual(main(args), 0)
            self.assertEqual(main(["email", "bad"]), 1)
            p.write_text("NaN")
            self.assertEqual(main(["check", str(p)]), 1)
            for args in [["check", str(p)+"-missing"], ["regex", "abc", "--pattern", "["]]:
                with self.assertRaises(SystemExit) as ctx:
                    main(args)
                self.assertEqual(ctx.exception.code, 2)

    @unittest.skipUnless(importlib.util.find_spec("flask"), "Flask not installed")
    def test_flask_reject_nonstandard_json(self):
        from flask import Flask
        from validpykit.integrations.flask import validate_json
        app = Flask(__name__)
        @app.post("/")
        @validate_json(Schema({}))
        def route():
            return {"ok": True}
        with app.test_client() as client:
            self.assertEqual(client.post("/", data='{"x":NaN}', content_type="application/json").status_code, 422)
            self.assertEqual(client.post("/", data="not json").status_code, 422)
            self.assertEqual(client.post("/", json={"x": 1}).status_code, 200)
