"""Verify compiled wellmanifest/registry Policy DSL projection for autogrammar/nlp2uri."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
import yaml

from nlp2uri.dsl_registry import RegistryVerificationError, verify_projection_sidecar

ROOT = Path(__file__).resolve().parents[1]


def test_schemes_projection_matches_registry_yaml() -> None:
    proj_path = ROOT / "src" / "nlp2uri" / "generated" / "schemes-registry.json"
    toon_path = ROOT / "src" / "nlp2uri" / "generated" / "schemes-registry.toon"
    assert toon_path.is_file()

    doc, _meta = verify_projection_sidecar(proj_path)
    raw_yaml = yaml.safe_load((ROOT / "schemas" / "registry.yaml").read_text(encoding="utf-8"))
    expected = sorted(raw_yaml["schemes"].keys())
    actual = sorted(entry["scheme"] for entry in doc["entries"])
    assert actual == expected


def test_verify_projection_sidecar_fails_closed_on_tamper_and_authority(tmp_path: Path) -> None:
    src_proj = ROOT / "src" / "nlp2uri" / "generated" / "schemes-registry.json"
    dst_proj = tmp_path / "schemes-registry.json"
    shutil.copy2(src_proj, dst_proj)
    shutil.copy2(Path(f"{src_proj}.meta.json"), Path(f"{dst_proj}.meta.json"))

    dst_proj.write_bytes(dst_proj.read_bytes() + b"\n")
    with pytest.raises(RegistryVerificationError, match="REG-DRIFT-001"):
        verify_projection_sidecar(dst_proj)

    doc = json.loads(src_proj.read_text(encoding="utf-8"))
    doc["grants_execution_authority"] = True
    dst_proj.write_text(json.dumps(doc), encoding="utf-8")
    with pytest.raises(RegistryVerificationError, match="REG-AUTH-001"):
        verify_projection_sidecar(dst_proj)
