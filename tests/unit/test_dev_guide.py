"""The developer guides of docs/dev/ against the code they walk through: every block marked `<!-- excerpt <path> -->` is in that
file verbatim, and every relative link names a file or folder of the repository."""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]

GUIDES = sorted((ROOT / "docs" / "dev").glob("*.md"))

EXCERPT = re.compile(r"<!-- excerpt (\S+) -->\n```\w*\n(.*?)```", re.DOTALL)

LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")


def _excerpts():
    for guide in GUIDES:
        for n, (path, body) in enumerate(EXCERPT.findall(guide.read_text(encoding="utf-8"))):
            yield pytest.param(path, body, id=f"{guide.name}-{n}-{path}")


def _links():
    for guide in GUIDES:
        for target in LINK.findall(guide.read_text(encoding="utf-8")):
            if "://" not in target:
                yield pytest.param(guide, target, id=f"{guide.name}-{target}")


def test_there_is_a_guide_with_excerpts():
    assert GUIDES and list(_excerpts())


@pytest.mark.parametrize("path, body", _excerpts())
def test_an_excerpt_is_in_its_file_verbatim(path, body):
    assert body in (ROOT / path).read_text(encoding="utf-8"), f"{path} no longer has the excerpt of the guide"


@pytest.mark.parametrize("guide, target", _links())
def test_a_link_names_a_file_of_the_repository(guide, target):
    assert (guide.parent / target).exists(), f"{guide.name} links to {target}, which does not exist"
