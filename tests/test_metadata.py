import importlib.util
import json
import re
import unittest

from tools.metadata import LICENSE_FILES, update

HAS_TOMLLIB = importlib.util.find_spec("tomllib") is not None
if HAS_TOMLLIB:
    import tomllib


class NpmMetadataTests(unittest.TestCase):
    def test_preserves_layout_and_other_fields(self):
        for source, expected in (
            ('{"name":"demo"}', '{"license": "SEE LICENSE IN LICENSE","name":"demo"}'),
            (
                '{\r\n\t"name": "demo",\r\n\t"nested": {"license":"Other"}\r\n}',
                '{\r\n\t"license": "SEE LICENSE IN LICENSE",\r\n\t"name": "demo",'
                '\r\n\t"nested": {"license":"Other"}\r\n}',
            ),
            ("{\n}", '{\n  "license": "SEE LICENSE IN LICENSE"\n}'),
        ):
            with self.subTest(source=source):
                updated = update("package.json", source)
                self.assertEqual(updated, expected)
                self.assertEqual(update("package.json", updated), updated)
                self.assertEqual(json.loads(updated)["license"], "SEE LICENSE IN LICENSE")

    def test_refuses_conflicts_and_malformed_documents(self):
        for source in (
            '{"license": "MIT"}', '{"license": null}',
            '{"license": {"type": "MIT"}}', '{"licenses": []}',
            '{"license": "MIT", "licens\\u0065": "SEE LICENSE IN LICENSE"}',
            '{"other": {"duplicate": 1, "duplicate": 2}}',
            '{"value": NaN}', '{"name": "demo", }', '[]',
        ):
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, "package.json"):
                update("package.json", source)

    def test_rejects_unknown_manifest(self):
        with self.assertRaisesRegex(ValueError, "unsupported package manifest"):
            update("setup.cfg", "")


@unittest.skipUnless(HAS_TOMLLIB, "TOML edits require Python 3.11")
class TomlMetadataTests(unittest.TestCase):
    def test_cargo_preserves_comments_and_other_tables(self):
        source = (
            '# manifest\r\n[ "package" ] # package comment\r\nname = "demo"\r\n'
            '[workspace.package]\r\nlicense = "MIT"'
        )
        expected = source.replace('name =', 'license-file = "LICENSE"\r\nname =')
        updated = update("Cargo.toml", source)
        self.assertEqual(updated, expected)
        self.assertEqual(update("Cargo.toml", updated), updated)

    def test_python_inserts_missing_fields_in_project_table(self):
        source = (
            '[project]\nname = "demo"\nclassifiers = [" Development Status :: 4 - Beta"]\n'
            '[tool.poetry]\nclassifiers = ["Programming Language :: Python"]\n'
            '[tool.example]\nname = "custom"\nnumber = nan\n'
        )
        expected = source.replace(
            '[project]\n', '[project]\nlicense = "LicenseRef-FiddyCent"\n'
            f'license-files = {json.dumps(LICENSE_FILES)}\n',
        )
        updated = update("pyproject.toml", source)
        self.assertEqual(updated, expected)
        self.assertEqual(update("pyproject.toml", updated), updated)

    def test_python_keeps_existing_notices_and_formatting(self):
        source = (
            "[project]\r\nname = 'demo'\r\nlicense = 'LicenseRef-FiddyCent'\r\n"
            "'license-files' = [\r\n    'LICENSE',\r\n    'third-party/*', # from upstream\r\n]"
        )
        expected = source.replace(
            "'license-files' = [", "'license-files' = ["
            '\r\n    "SCHEDULE-A-FORBIDDEN-ENTITIES.md",\r\n    "NOTICE.md",',
        )
        updated = update("pyproject.toml", source)
        self.assertEqual(updated, expected)
        self.assertEqual(update("pyproject.toml", updated), updated)

    def test_python_extends_empty_or_inline_arrays(self):
        for source in ('license-files = []', 'license-files = ["NOTICE.md", "COPYING"]'):
            with self.subTest(source=source):
                updated = update("pyproject.toml", "[project]\n" + source)
                patterns = tomllib.loads(updated)["project"]["license-files"]
                self.assertTrue(set(LICENSE_FILES) <= set(patterns))
                self.assertEqual(patterns.count("NOTICE.md"), 1)
                if "COPYING" in source:
                    self.assertIn("COPYING", patterns)
                self.assertEqual(update("pyproject.toml", updated), updated)

    def test_refuses_toml_conflicts_and_malformed_documents(self):
        for filename, sources in {
            "Cargo.toml": (
                '[package]\nlicense = "MIT"', '[package]\nlicense-file = "COPYING"',
                '[package]\nlicense.workspace = true', '[package]\nlicense-file.workspace = true',
                '[workspace]\nmembers = ["lib"]', '[package\nname = "demo"',
                '[[package]]\nname = "demo"', '[package]\nname = "demo"\n[package]',
            ),
            "pyproject.toml": (
                '[project]\nlicense = "MIT"', '[project]\nlicense = {file = "LICENSE"}',
                '[project]\ndynamic = ["license"]', '[project]\ndynamic = ["license-files"]',
                '[project]\nlicense-files = [1]', '[project]\nlicense-files = "NOTICE.md"',
                '[project]\nname = "demo"\n[tool.poetry]\nlicense = "MIT"',
                '[project]\nname = "demo"\n[tool.setuptools]\nlicense-files = ["NOTICE*"]',
                '[tool.poetry]\nname = "demo"', '[project]\nname = ',
            ),
        }.items():
            for source in sources:
                with self.subTest(source=source), self.assertRaisesRegex(ValueError, filename):
                    update(filename, source)

    def test_python_refuses_license_classifiers_in_project_and_poetry(self):
        for section in ('[project]\n', '[project]\ndynamic = ["classifiers"]\n[tool.poetry]\n'):
            for classifier in ('License :: OSI Approved :: MIT License',
                               ' \tLicense :: OSI Approved :: MIT License'):
                source = f'{section}classifiers = [{json.dumps(classifier)}]\n'
                with self.subTest(source=source), self.assertRaisesRegex(ValueError, "license classifiers"):
                    update("pyproject.toml", source)

    def test_python_refuses_malformed_classifier_lists(self):
        for table, section in (
            ("project", "[project]\n"),
            ("tool.poetry", "[project]\n[tool.poetry]\n"),
        ):
            for value in ('"Development Status :: 4 - Beta"', '[1]'):
                source = f"{section}classifiers = {value}\n"
                message = re.escape(f"{table}.classifiers must be an array of strings")
                with self.subTest(source=source), self.assertRaisesRegex(ValueError, message):
                    update("pyproject.toml", source)

    def test_refuses_to_edit_a_toml_header_inside_a_string(self):
        source = (
            "project.name = 'demo'\n"
            'description = """\n[project]\ntext\n"""\n'
        )
        with self.assertRaisesRegex(ValueError, "could not safely edit"):
            update("pyproject.toml", source)

    def test_refuses_to_edit_a_toml_array_inside_a_string(self):
        source = (
            '[project]\nlicense = "LicenseRef-FiddyCent"\n'
            '"license-fi\\u006ces" = ["COPYING"]\n'
            'description = """\nlicense-files = [\n]\n"""\n'
        )
        with self.assertRaisesRegex(ValueError, "could not safely edit"):
            update("pyproject.toml", source)


@unittest.skipIf(HAS_TOMLLIB, "only tests the Python 3.9 and 3.10 fallback")
class OlderPythonMetadataTests(unittest.TestCase):
    def test_has_clear_toml_error(self):
        with self.assertRaisesRegex(ValueError, "TOML metadata edits require Python 3.11"):
            update("Cargo.toml", "[package]\n")
