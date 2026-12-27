"""Run with python3 -m unittest discover -s scripts."""

import json
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import generate


def page(names, total=None, more=False, visibility="PUBLIC"):
    nodes = [{"repository": {"nameWithOwner": name, "visibility": visibility}} for name in names]
    return {"data": {"user": {"pullRequests": {
        "totalCount": len(nodes) if total is None else total,
        "pageInfo": {"hasNextPage": more},
        "nodes": nodes,
    }}}}


class ProfileTests(unittest.TestCase):
    def test_rank_all_pages_and_break_ties_by_name(self):
        pages = [
            page(["a/z", "b/c", "d/x", "e/x", "C/x"], total=8, more=True),
            page(["e/x", "d/x", "e/x"], total=8),
        ]
        self.assertEqual(generate.top_projects(pages), [
            {"repo": "e/x", "count": 3}, {"repo": "d/x", "count": 2},
            {"repo": "a/z", "count": 1}, {"repo": "b/c", "count": 1},
        ])

    def test_only_external_public_repositories(self):
        names = ["one/a", "two/b", "three/c", "four/d"]
        pages = [
            page(["a/hidden"] * 2, total=10, more=True, visibility="PRIVATE"),
            page(["b/hidden"] * 2, total=10, more=True, visibility="INTERNAL"),
            page([f"{generate.OWNER.upper()}/project"] * 2 + names, total=10),
        ]
        self.assertCountEqual([p["repo"] for p in generate.top_projects(pages)], names)

    def test_partial_responses_do_not_replace_the_profile(self):
        names = ["a/a", "b/b", "c/c", "d/d"]
        for pages in ([], [page(names, more=True)], [page(names, total=5)],
                      [page(names[:3])], [{"errors": [{"message": "unavailable"}]}]):
            with self.subTest(pages=pages), self.assertRaises(ValueError):
                generate.top_projects(pages)

    def test_snapshot_renders_matching_links_and_images(self):
        projects = generate.top_projects([page(["new/project"] * 2 + ["a/b", "b/c", "c/d"])])
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            generate.build_assets(out, projects)
            snapshot = json.loads((out / "projects.json").read_text())
            self.assertEqual(snapshot, projects)
            readme = generate.build_readme("assets", snapshot)
            for i, project in enumerate(snapshot, 1):
                url = "https://github.com/" + project["repo"]
                self.assertIn(f'href="{url}"', readme)
                self.assertIn(f'href="{url}/pulls?q=is%3Apr+is%3Amerged+author%3A{generate.OWNER}"', readme)
                count = ET.parse(out / f"entry-{i}-count-dark.svg").getroot()
                self.assertTrue(count.attrib["aria-label"].startswith(f'{project["count"]} merged'))
            refs = set(re.findall(r'assets/([^"]+\.svg)', readme))
            # The workflow adds the two contribution graphs separately.
            self.assertEqual(refs - {"snake-dark.svg", "snake-light.svg"},
                             {p.name for p in out.glob("*.svg")})
            for file in out.glob("*.svg"):
                ET.parse(file)
