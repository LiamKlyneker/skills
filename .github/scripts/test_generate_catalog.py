#!/usr/bin/env python3
"""Tests for how `generate_catalog.py` reads props declarations out of a bundled d.ts.

Standard library `unittest` only, for the same reason as the script itself.

    python3 .github/scripts/test_generate_catalog.py
"""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[2]
    / "plugins/figma-tools/skills/ds-catalog/scripts/generate_catalog.py"
)
_spec = importlib.util.spec_from_file_location("generate_catalog", SCRIPT)
assert _spec and _spec.loader
catalog = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(catalog)


def collect(src: str) -> tuple[dict[str, dict], list[str]]:
    components, unresolved = catalog.collect_components(src, "the package root", set())
    return {c["name"]: c for c in components}, unresolved


class PropsDeclarationTests(unittest.TestCase):
    def test_braceless_alias_does_not_take_the_next_declarations_body(self) -> None:
        src = """\
type AProps = X | Y;
interface BProps {
    variant: "a" | "b";
}
declare const A: React.FC<AProps>;
declare const B: React.FC<BProps>;
"""
        components, unresolved = collect(src)
        self.assertEqual(components["B"]["axes"], [("variant", ["a", "b"])])
        self.assertEqual(components["A"]["axes"], [])
        about_a = [u for u in unresolved if u.startswith("`A`")]
        self.assertEqual(len(about_a), 1)
        self.assertIn("alias without a body", about_a[0])
        self.assertNotIn("not declared", about_a[0])
        self.assertFalse([u for u in unresolved if u.startswith("`B`")])

    def test_undeclared_props_name_is_reported_as_not_declared(self) -> None:
        src = "declare const C: React.FC<CProps>;\n"
        _, unresolved = collect(src)
        self.assertEqual(len(unresolved), 1)
        self.assertIn("`CProps`, which is not declared in this file", unresolved[0])

    def test_prop_typed_by_a_literal_union_alias_takes_its_values(self) -> None:
        src = """\
type BadgeVariant =
    | "positive"
    | "negative";
interface BadgeProps {
    variant: BadgeVariant;
}
declare const Badge: React.FC<BadgeProps>;
"""
        components, unresolved = collect(src)
        self.assertEqual(
            components["Badge"]["axes"], [("variant", ["positive", "negative"])]
        )
        self.assertEqual(unresolved, [])


if __name__ == "__main__":
    unittest.main()
