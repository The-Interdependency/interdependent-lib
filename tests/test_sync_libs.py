"""Local Git fixtures exercise producer resolution and the actual mirror copy."""
# === CHECKS ===
# id: check_mirror_missing_layout
#   proves: mirror_resolve_before_copy
#   call: self::test_missing_package_leaves_all_mirrors_unchanged
#   mutates: filesystem
#   cleanup: tempdir_teardown
# id: check_mirror_exact_provenance
#   proves: mirror_identity_is_not_runtime_authority
#   call: self::test_complete_sync_records_exact_source_trees
#   mutates: filesystem
#   cleanup: tempdir_teardown
# === END CHECKS ===

import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("sync_libs", ROOT / "scripts/sync_libs.py")
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)


def fixtures(root, missing=False):
    sources = {}
    for name, (_, package) in sync.SOURCES.items():
        repo = root / name
        repo.mkdir()
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        actual = "ucns" if name == "ucns" and missing else package
        directory = repo / actual
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "__init__.py").write_text(f"PRODUCER = {name!r}\n")
        (directory / "README.md").write_text("upstream documentation\n")
        subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
        subprocess.run(["git", "-C", str(repo), "-c", "user.name=test", "-c",
                        "user.email=test@example.invalid", "commit", "-qm", "fixture"], check=True)
        sources[name] = (str(repo), package)
    return sources


def test_missing_package_leaves_all_mirrors_unchanged():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        sources = fixtures(root, missing=True)
        target = root / "consumer"
        target.mkdir()
        with pytest.raises(ValueError, match="missing or unsafe package directory: ucns:src/ucns"):
            sync.sync_sources(target, sources)
        assert not (target / "libs").exists()


def test_complete_sync_records_exact_source_trees():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        sources = fixtures(root)
        target = root / "consumer"
        mirror = target / "libs/ucns/src"
        mirror.mkdir(parents=True)
        (mirror / "stale.py").write_text("obsolete\n")
        (mirror / "README.md").write_text("consumer documentation\n")
        (target / "pyproject.toml").write_text("frozen runtime pins\n")
        receipt = sync.sync_sources(target, sources)
        assert set(receipt["sources"]) == set(sources)
        for name, (url, package) in sources.items():
            assert receipt["sources"][name]["commit"] == sync.git(Path(url), "rev-parse", "HEAD")
            assert receipt["sources"][name]["package_tree"] == sync.git(Path(url), "rev-parse", f"HEAD:{package}")
            assert (target / f"libs/{name}/src/__init__.py").read_bytes() == (Path(url) / package / "__init__.py").read_bytes()
        assert not (mirror / "stale.py").exists()
        assert (mirror / "README.md").read_text() == "consumer documentation\n"
        assert (target / "pyproject.toml").read_text() == "frozen runtime pins\n"
        assert json.loads((target / "libs/sync-provenance.json").read_text()) == receipt


def test_incomplete_producer_set_is_rejected():
    with tempfile.TemporaryDirectory() as tmp:
        with pytest.raises(ValueError, match="complete four-producer"):
            sync.sync_sources(Path(tmp), {})
