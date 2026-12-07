# ratios: loc_comments=51:30 imports_exports=4:2 calls_definitions=22:2
"""Refresh source mirrors, not runtime dependency pins; publish only as one Git commit.

All producers and package layouts resolve before any mirror is changed. A failed
copy exits nonzero and must not be committed. This helper never commits or pushes.
"""

# === MODULE_BUILD ===
# id: interdependent_source_mirror_sync
#   module_name: sync_libs
#   module_kind: adapter
#   summary: Resolve four exact upstream package trees before refreshing maintenance mirrors with provenance.
#   owner: interdependent-lib maintainers
#   public_surface: sync_sources
#   internal_surface: git
#   auth_boundary: none
#   storage_boundary: write
#   network_boundary: external
#   user_data_boundary: none
#   admin_only: false
#   tests: tests/test_sync_libs.py
#   rollout: scheduled or manual sync workflow
#   rollback: revert the complete mirror/provenance commit
# === END MODULE_BUILD ===
# === CONTRACTS ===
# id: mirror_resolve_before_copy
#   given: one required producer cannot be fetched or its package directory is missing
#   then: no source mirror is modified and no successful provenance is published
# id: mirror_identity_is_not_runtime_authority
#   given: all source mirrors are refreshed
#   then: each records exact commit and package subtree, while runtime pins remain unchanged
# === END CONTRACTS ===

import json
from pathlib import Path
import subprocess
import tempfile

SOURCES = {
    "pcea": ("https://github.com/The-Interdependency/PCEA.git", "pcea"),
    "ptcna": ("https://github.com/The-Interdependency/ptcna.git", "ptcna"),
    "ucns": ("https://github.com/The-Interdependency/ucns.git", "src/ucns"),
    "aimmh": ("https://github.com/The-Interdependency/aimmh.git", "aimmh_lib"),
}


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()


def sync_sources(root: Path, sources=None) -> dict:
    sources = SOURCES if sources is None else sources
    if set(sources) != set(SOURCES):
        raise ValueError("the complete four-producer mirror set is required")
    root = root.resolve()
    with tempfile.TemporaryDirectory(prefix="interdependent-sync-") as tmp:
        resolved = {}
        for name, (url, package) in sources.items():
            checkout = Path(tmp) / name
            subprocess.run(["git", "clone", "--depth", "1", "--", url, str(checkout)], check=True)
            commit = git(checkout, "rev-parse", "HEAD")
            source = checkout / package
            if not source.is_dir() or not source.resolve().is_relative_to(checkout):
                raise ValueError(f"missing or unsafe package directory: {name}:{package}@{commit}")
            tree = git(checkout, "rev-parse", f"{commit}:{package}")
            if git(checkout, "cat-file", "-t", tree) != "tree":
                raise ValueError(f"package is not a tracked tree: {name}:{package}")
            resolved[name] = (source, {"repository": url, "commit": commit,
                                      "package_path": package, "package_tree": tree})
        # Validate all destinations, including parent symlinks, before any write.
        for name in resolved:
            dest = root / "libs" / name / "src"
            if any(p.is_symlink() for p in (dest, dest.parent, dest.parent.parent)):
                raise ValueError(f"refusing symlink mirror destination: {dest}")
        for name, (source, _) in resolved.items():
            dest = root / "libs" / name / "src"
            dest.mkdir(parents=True, exist_ok=True)
            subprocess.run(["rsync", "-a", "--delete", "--exclude=README.md",
                            f"{source}/", f"{dest}/"], check=True)
        receipt = {
            "schema": "interdependent-lib.source-mirrors.v1",
            "purpose": "maintenance mirrors, not runtime dependency pins or status transfer",
            "excluded": ["README.md at any depth; consumer-owned README files are retained"],
            "sources": {name: data for name, (_, data) in resolved.items()},
        }
        (root / "libs/sync-provenance.json").write_text(
            json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return receipt


if __name__ == "__main__":
    sync_sources(Path(__file__).resolve().parents[1])
# ratios: loc_comments=51:30 imports_exports=4:2 calls_definitions=22:2
