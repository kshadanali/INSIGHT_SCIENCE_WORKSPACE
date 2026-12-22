"""Public GitHub repository reference checker (offline-first, no API keys needed).

Purpose:
- Help review README notes, software licenses, and citation metadata for public
  GitHub references.
- Explicitly warns against blind code copying.

Privacy & Cost Safety:
- Requires NO paid APIs and NO API keys.
- Defaults to `allow_network=False` so offline verification demos never make
  network requests.
- Never clones repositories, downloads executable code, or submits tasks.
"""

import json
from typing import Optional
import urllib.error
import urllib.request

# Common open-source licenses categorized for quick reference screening
PERMISSIVE_LICENSES = {"MIT", "BSD-2-Clause", "BSD-3-Clause", "Apache-2.0", "ISC", "Unlicense"}
COPYLEFT_LICENSES = {"GPL-2.0", "GPL-3.0", "LGPL-2.1", "LGPL-3.0", "AGPL-3.0", "MPL-2.0"}

SAFETY_WARNING = (
    "Do NOT copy code blindly. Always read the README, confirm license compatibility, "
    "verify algorithms independently, and cite references properly."
)


def classify_license(license_id: str) -> dict[str, str]:
    """Classify an SPDX license identifier into a human-friendly review status."""
    cleaned = (license_id or "").strip()
    if cleaned in PERMISSIVE_LICENSES:
        return {
            "category": "permissive",
            "guidance": f"{cleaned}: generally permissive; retain copyright/license notice if referenced.",
        }
    if cleaned in COPYLEFT_LICENSES:
        return {
            "category": "copyleft",
            "guidance": f"{cleaned}: copyleft terms apply — manual legal/license review required before reuse.",
        }
    return {
        "category": "unknown_or_missing",
        "guidance": (
            f"{cleaned or 'None'}: license unclear or missing — do NOT reuse code; "
            "consult README/repository owner manually."
        ),
    }


def evaluate_reference_metadata(repo: dict[str, object]) -> dict[str, object]:
    """Assess one public GitHub repository reference dictionary (100% offline)."""
    name = str(repo.get("full_name", "unknown/repo"))
    url = str(repo.get("html_url", f"https://github.com/{name}"))
    license_id = str(repo.get("license", "")).strip()
    readme_summary = str(repo.get("readme_summary", "")).strip()
    citation_note = str(repo.get("citation_note", "")).strip()

    license_info = classify_license(license_id)
    has_readme = bool(readme_summary)
    has_citation = bool(citation_note)

    # Automated screening passes only when basic README + permissive license metadata exist
    if has_readme and license_info["category"] == "permissive":
        status = "PASSED"
    elif license_info["category"] == "unknown_or_missing":
        status = "MANUAL_REVIEW"
    else:
        status = "MANUAL_REVIEW"

    return {
        "repository": name,
        "url": url,
        "check_type": "automated_metadata_screen",
        "has_readme_summary": has_readme,
        "readme_summary": readme_summary or "(missing — inspect repository README manually)",
        "license": license_id or "Unknown",
        "license_category": license_info["category"],
        "license_guidance": license_info["guidance"],
        "has_citation_note": has_citation,
        "citation_note": citation_note or "(add citation note before referencing)",
        "status": status,
        "warning": SAFETY_WARNING,
    }


def fetch_public_github_metadata(
    full_name: str, allow_network: bool = False, timeout_s: int = 8
) -> dict[str, object]:
    """Optionally query GitHub's unauthenticated public API (no API key required).

    When `allow_network=False` (default), returns an offline placeholder note so
    automated verification works safely without internet access.
    """
    if not allow_network:
        return {
            "full_name": full_name,
            "html_url": f"https://github.com/{full_name}",
            "license": "",
            "readme_summary": "",
            "note": "Offline mode enabled (allow_network=False); no HTTP request made.",
        }

    api_url = f"https://api.github.com/repos/{full_name}"
    req = urllib.request.Request(
        api_url, headers={"User-Agent": "INSIGHT_SCIENCE_WORKSPACE-ReferenceChecker/1.0"}
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        license_obj = data.get("license") or {}
        return {
            "full_name": data.get("full_name", full_name),
            "html_url": data.get("html_url", f"https://github.com/{full_name}"),
            "license": license_obj.get("spdx_id", "") or "",
            "readme_summary": str(data.get("description") or "").strip(),
            "stars": data.get("stargazers_count", 0),
        }
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return {
            "full_name": full_name,
            "html_url": f"https://github.com/{full_name}",
            "license": "",
            "readme_summary": "",
            "error": f"Public metadata lookup failed: {exc}",
        }


def review_reference_list(
    references: list[dict[str, object]], allow_network: bool = False
) -> dict[str, object]:
    """Evaluate a list of GitHub repository reference dictionaries."""
    evaluations = []
    for ref in references:
        enriched = dict(ref)
        if allow_network and not enriched.get("readme_summary"):
            fetched = fetch_public_github_metadata(
                str(enriched.get("full_name", "")), allow_network=True
            )
            for key, value in fetched.items():
                enriched.setdefault(key, value)
        evaluations.append(evaluate_reference_metadata(enriched))

    return {
        "check_type": "automated_metadata_screen",
        "network_enabled": allow_network,
        "total_references": len(evaluations),
        "warning": SAFETY_WARNING,
        "references": evaluations,
    }


def main() -> None:
    """Offline self-check using synthetic public repository reference entries."""
    sample_refs: list[dict[str, object]] = [
        {
            "full_name": "scipy/scipy",
            "html_url": "https://github.com/scipy/scipy",
            "license": "BSD-3-Clause",
            "readme_summary": "Fundamental algorithms for scientific computing in Python.",
            "citation_note": "Virtanen et al. (2020), Nature Methods.",
        },
        {
            "full_name": "example/unlicensed-notes",
            "html_url": "https://github.com/example/unlicensed-notes",
            "license": "",
            "readme_summary": "Unverified community script collection.",
            "citation_note": "",
        },
    ]
    report = review_reference_list(sample_refs, allow_network=False)
    print("=== GitHub Reference Checker Self-Check (Offline Mode) ===")
    print(f"Safety warning: {report['warning']}")
    for item in report["references"]:
        print(
            f"  [{item['status']:<13}] {item['repository']} | "
            f"license={item['license']} ({item['license_category']})"
        )


if __name__ == "__main__":
    main()
