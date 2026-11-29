"""Scoped Xano preflight and deployment for manually registered catalog works.

The only remote contracts this tool can submit are the existing `media` table
and `POST /admin/catalog`. It never includes environment or record data.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

import httpx

from tools.session_revocation import blocks, identity, metadata_config

ROOT = Path(__file__).resolve().parents[1]
CHANGE = ROOT / "openspec/changes/permitir-cadastro-manual-obras-admin"
PRIVATE = ROOT / ".local/manual-catalog-deployment-2026-11-27-attempt3"
SOURCES = ("xano/table/media.xs", "xano/api/codeboxd/admin_catalog_POST.xs")
WORKSPACE = 147717
BRANCH = "v1"


def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def route(block):
    match = re.search(r'^query\s+(?:"([^"]+)"|(\w+))\s+verb=(\w+)', block, re.M)
    return (match[1] or match[2], match[3]) if match else None


def source_endpoint():
    endpoint = (ROOT / SOURCES[1]).read_text(encoding="utf-8").strip()
    if route(endpoint) != ("admin/catalog", "POST"):
        raise RuntimeError("local_candidate_scope_mismatch")
    if "i.external_source === 'manual'" not in endpoint:
        raise RuntimeError("local_endpoint_has_no_manual_mode")
    return endpoint


def configured_branch(client, base, headers):
    meta_origin = base.rsplit("/workspace/", 1)[0]
    response = client.get(f"{meta_origin}/workspace/{WORKSPACE}/branch", headers=headers)
    response.raise_for_status()
    branches = response.json()
    if (not isinstance(branches, list) or len(branches) != 1
            or branches[0].get("label") != BRANCH or branches[0].get("live") is not True):
        raise RuntimeError("xano_workspace_branch_does_not_match_reviewed_target")
    return {"workspace": WORKSPACE, "branch": BRANCH, "live": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError("Preserve previous evidence; choose a new output path")
    base, headers = metadata_config()
    if not base.endswith(f"/workspace/{WORKSPACE}"):
        raise RuntimeError("metadata_workspace_does_not_match_reviewed_target")
    local_table = (ROOT / SOURCES[0]).read_text(encoding="utf-8").strip()
    endpoint = source_endpoint()
    expected_ids = {identity(local_table), identity(endpoint)}
    if len(expected_ids) != 2 or "text external_source?" not in local_table or "text external_id?" not in local_table:
        raise RuntimeError("candidate_guid_scope_mismatch")

    PRIVATE.mkdir(parents=True, exist_ok=True)
    baseline_path = PRIVATE / "baseline-contracts.xs"
    backup_path = PRIVATE / "target-contract-backup.xs"
    approval_path = PRIVATE / "preview-approved.json"
    preview_path = PRIVATE / "preview-response.json"
    if not args.publish and (approval_path.exists() or preview_path.exists()):
        raise RuntimeError("existing_private_evidence_requires_manual_review")
    if args.publish and (not approval_path.exists() or not preview_path.exists()):
        raise RuntimeError("successful_preview_required_before_publication")

    report = {"layer": "xano_contract_preflight", "remote_writes": 1 if args.publish else 0,
              "records_included": False, "environment_included": False,
              "target": None, "passed": False}
    with httpx.Client(timeout=35, follow_redirects=False, trust_env=False) as client:
        report["target"] = configured_branch(client, base, headers)
        current_response = client.get(base + "/multidoc", headers={**headers, "x-data-source": "live"},
                                      params={"env": "false", "records": "false"})
        current_response.raise_for_status()
        current = current_response.text
        current_docs = blocks(current)
        by_id = {identity(doc): doc for doc in current_docs}
        if not expected_ids.issubset(by_id):
            raise RuntimeError("remote_contract_guids_do_not_match_candidate")
        if len(by_id) != len(current_docs):
            raise RuntimeError("ambiguous_remote_contract_guid")
        old_contracts = [by_id[key] for key in expected_ids]
        remote_table = by_id[identity(local_table)]
        remote_endpoint = by_id[identity(endpoint)]
        if "text external_source?" in remote_table or "text external_id?" in remote_table:
            raise RuntimeError("remote_schema_already_has_nullable_provider_fields")
        table_candidate = re.sub(r"(?m)^(\s*text external_source)$", r"\1?", remote_table, count=1)
        table_candidate = re.sub(r"(?m)^(\s*text external_id)$", r"\1?", table_candidate, count=1)
        if table_candidate == remote_table or "text external_source?" not in table_candidate or "text external_id?" not in table_candidate:
            raise RuntimeError("could_not_build_minimal_schema_delta")
        candidate_text = "\n---\n".join((table_candidate, endpoint)) + "\n"
        if len(blocks(candidate_text)) != 2:
            raise RuntimeError("candidate_contract_scope_mismatch")
        if baseline_path.exists() or backup_path.exists():
            if (not baseline_path.exists() or not backup_path.exists()
                    or baseline_path.read_text(encoding="utf-8") != current):
                raise RuntimeError("remote_contracts_changed_since_existing_backup")
        else:
            baseline_path.write_text(current, encoding="utf-8")
            backup_path.write_text("\n---\n".join(old_contracts) + "\n", encoding="utf-8")

        preview_response = client.post(
            base + "/multidoc/dry-run",
            headers={**headers, "Content-Type": "text/x-xanoscript", "x-data-source": "live"},
            params={"partial": "true", "env": "false", "records": "false",
                    "delete": "false", "transaction": "true"},
            content=candidate_text.encode("utf-8"),
        )
        preview_response.raise_for_status()
        preview = preview_response.json()
        preview_path.write_text(json.dumps(preview, indent=2, ensure_ascii=False), encoding="utf-8")
        operations = preview.get("operations", [])
        summary = [{"type": op.get("type"), "name": op.get("name"), "action": op.get("action")}
                   for op in operations if isinstance(op, dict)]
        warnings = preview.get("warnings") or []
        expected_ops = {("table", "media", "update"), ("query", "admin/catalog POST", "update")}
        actual_ops = {(op.get("type"), op.get("name"), op.get("action"))
                      for op in summary}
        report.update({"candidate_sha256": digest(candidate_text),
                       "baseline_sha256": digest(current), "operations": summary,
                       "operation_details_path": str(preview_path),
                       "warnings": len(warnings), "preview_has_records": bool(preview.get("has_records")),
                       "preview_has_env": bool(preview.get("has_env")),
                       "preview_http_status": preview_response.status_code})
        report["passed"] = (actual_ops == expected_ops and len(summary) == 2 and len(warnings) == 0
                            and not preview.get("has_records") and not preview.get("has_env")
                            and all(op.get("action") != "delete" for op in summary))
        if args.publish:
            approved = json.loads(approval_path.read_text(encoding="utf-8"))
            if (not report["passed"] or approved.get("candidate_sha256") != report["candidate_sha256"]
                    or approved.get("baseline_sha256") != report["baseline_sha256"]
                    or approved.get("operations") != summary):
                raise RuntimeError("candidate_or_remote_baseline_differs_from_approved_preview")
            publication_response = client.post(
                base + "/multidoc",
                headers={**headers, "Content-Type": "text/x-xanoscript", "x-data-source": "live"},
                params={"partial": "true", "env": "false", "records": "false",
                        "delete": "false", "transaction": "true"},
                content=candidate_text.encode("utf-8"),
            )
            (PRIVATE / "publication-response.json").write_text(
                publication_response.text, encoding="utf-8")
            publication_response.raise_for_status()
            after_response = client.get(base + "/multidoc", headers={**headers, "x-data-source": "live"},
                                        params={"env": "false", "records": "false"})
            after_response.raise_for_status()
            after = blocks(after_response.text)
            after_by_id = {identity(doc): doc for doc in after}
            changed = sorted(key for key in expected_ids if by_id.get(key) != after_by_id.get(key))
            unrelated_changed = any(by_id.get(key) != after_by_id.get(key)
                                    for key in by_id.keys() - expected_ids)
            added = sorted(after_by_id.keys() - by_id.keys())
            removed = sorted(by_id.keys() - after_by_id.keys())
            published_table = after_by_id.get(identity(local_table), "")
            published_endpoint = after_by_id.get(identity(endpoint), "")
            report.update({"published": True, "changed_contracts": len(changed),
                           "unrelated_contracts_changed": unrelated_changed,
                           "contracts_added": len(added), "contracts_removed": len(removed),
                           "schema_optional_fields_confirmed":
                               "text external_source?" in published_table and "text external_id?" in published_table,
                           "manual_endpoint_confirmed": "i.external_source === 'manual'" in published_endpoint})
            report["passed"] = (not unrelated_changed and not added and not removed
                                and set(changed) == expected_ids
                                and report["schema_optional_fields_confirmed"]
                                and report["manual_endpoint_confirmed"])
        elif report["passed"]:
            approval_path.write_text(json.dumps({"candidate_sha256": report["candidate_sha256"],
                                                  "baseline_sha256": report["baseline_sha256"],
                                                  "operations": summary}, indent=2), encoding="utf-8")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
