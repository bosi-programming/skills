import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "import-graph.py"


def run(root, *args):
    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(root), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    return result


def graph(root, *args):
    result = run(root, *args)
    if result.returncode != 0:
        raise AssertionError(result.stderr)
    return json.loads(result.stdout)


def edge(data, source, target):
    return next((e for e in data["edges"] if e["from"] == source and e["to"] == target), None)


class ImportGraph(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_compact_preserves_graph(self):
        self.write("a/x.py", "from b import y\n")
        self.write("b/y.py", "x = 1\n")
        short = run(self.root, "--compact")
        self.assertEqual(json.loads(short.stdout), graph(self.root))
        self.assertEqual(len(short.stdout.splitlines()), 1)

    def write(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_counts_a_relative_import_between_units(self):
        self.write("ui/button.tsx", "import { total } from '../domain/cart';\n")
        self.write("domain/cart.ts", "export const total = 1;\n")
        data = graph(self.root)
        self.assertEqual(data["units"], ["domain", "ui"])
        found = edge(data, "ui", "domain")
        self.assertIsNotNone(found)
        self.assertEqual(found["count"], 1)
        self.assertEqual(found["examples"], ["ui/button.tsx:1 ../domain/cart"])

    def test_reads_require_dynamic_import_and_re_export(self):
        self.write("a/x.js", "const b = require('../b/y');\nconst c = import('../c/z');\nexport * from '../b/w';\n")
        self.write("b/y.js", "")
        self.write("c/z.js", "")
        data = graph(self.root)
        self.assertEqual(edge(data, "a", "b")["count"], 2)
        self.assertEqual(edge(data, "a", "c")["count"], 1)

    def test_resolves_a_path_alias(self):
        self.write("src/ui/page.ts", "import { db } from '@/infra/db';\n")
        self.write("src/infra/db.ts", "")
        data = graph(self.root / "src", "--alias", "@/=.")
        self.assertEqual(edge(data, "ui", "infra")["count"], 1)

    def test_resolves_an_alias_against_the_root_at_depth_two(self):
        self.write("src/ui/page.ts", "import { db } from '~/src/infra/db';\n")
        self.write("src/infra/db.ts", "")
        data = graph(self.root, "--depth", "2", "--alias", "~/=.")
        self.assertEqual(data["units"], ["src/infra", "src/ui"])
        self.assertEqual(edge(data, "src/ui", "src/infra")["count"], 1)

    def test_resolves_a_workspace_package_name(self):
        self.write("libs/core/package.json", json.dumps({"name": "@acme/core"}))
        self.write("libs/core/index.ts", "")
        self.write("libs/web/index.ts", "import { x } from '@acme/core/deep';\nimport y from '@acme/core';\n")
        data = graph(self.root, "--depth", "2")
        self.assertEqual(edge(data, "libs/web", "libs/core")["count"], 2)

    def test_resolves_python_relative_and_absolute_imports(self):
        self.write("app/__init__.py", "")
        self.write("app/api/__init__.py", "")
        self.write("app/api/routes.py", "from ..domain import orders\nimport app.infra.db\nfrom app.domain.orders import Order\n")
        self.write("app/domain/__init__.py", "")
        self.write("app/domain/orders.py", "")
        self.write("app/infra/__init__.py", "")
        self.write("app/infra/db.py", "")
        data = graph(self.root, "--depth", "2")
        self.assertEqual(edge(data, "app/api", "app/domain")["count"], 2)
        self.assertEqual(edge(data, "app/api", "app/infra")["count"], 1)

    def test_ignores_same_unit_and_external_imports(self):
        self.write("a/one.ts", "import React from 'react';\nimport { two } from './two';\nimport os from 'node:os';\n")
        self.write("a/two.ts", "")
        self.write("a/three.py", "import json\n")
        data = graph(self.root)
        self.assertEqual(data["edges"], [])

    def test_skips_dependency_and_build_folders(self):
        self.write("a/x.ts", "")
        self.write("node_modules/pkg/index.js", "import '../../a/x';\n")
        self.write("dist/out.js", "import '../a/x';\n")
        self.write(".cache/c.js", "import '../a/x';\n")
        data = graph(self.root)
        self.assertEqual(data["units"], ["a"])
        self.assertEqual(data["edges"], [])

    def test_reports_a_cycle(self):
        self.write("a/x.ts", "import '../b/y';\n")
        self.write("b/y.ts", "import '../c/z';\n")
        self.write("c/z.ts", "import '../a/x';\n")
        self.write("d/w.ts", "import '../a/x';\n")
        data = graph(self.root)
        self.assertEqual(data["cycles"], [["a", "b", "c"]])

    def test_files_at_the_root_belong_to_the_root_unit(self):
        self.write("main.ts", "import '../outside';\nimport './a/x';\n")
        self.write("a/x.ts", "")
        data = graph(self.root)
        self.assertEqual(edge(data, ".", "a")["count"], 1)

    def test_keeps_at_most_three_examples(self):
        for index in range(5):
            self.write(f"a/f{index}.ts", "import '../b/y';\n")
        self.write("b/y.ts", "")
        found = edge(graph(self.root), "a", "b")
        self.assertEqual(found["count"], 5)
        self.assertEqual(len(found["examples"]), 3)

    def test_fails_on_a_missing_root(self):
        result = run(self.root / "nope")
        self.assertEqual(result.returncode, 2)
        self.assertIn("not a folder", result.stderr)


if __name__ == "__main__":
    unittest.main()
