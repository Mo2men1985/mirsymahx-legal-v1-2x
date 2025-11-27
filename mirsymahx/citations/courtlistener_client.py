import os
import re
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional

try:
    import requests
except Exception:  # pragma: no cover - requests might be missing in minimal envs
    requests = None


def _normalize_with_eyecite(text: str) -> Optional[str]:
    try:
        import eyecite

        cleaned_text = eyecite.clean_text(text, ["html", "inline_whitespace"])
        cites = eyecite.get_citations(cleaned_text)
        if not cites:
            return None
        return str(cites[0].corrected_citation()).lower()
    except Exception:
        return None


def normalize_citation(text: str) -> str:
    """Normalize citation text for downstream lookup.

    Uses eyecite when available for canonicalization, otherwise falls back to
    whitespace collapsing and lower-casing.
    """

    eyecite_normalized = _normalize_with_eyecite(text)
    if eyecite_normalized:
        return eyecite_normalized

    cleaned = re.sub(r"\s+", " ", text or "").strip()
    return cleaned.lower()


def _remote_lookup(normalized: str) -> Dict[str, Any]:
    if not requests:
        return {}

    base_url = os.getenv("COURTLISTENER_BASE_URL", "https://www.courtlistener.com")
    token = os.getenv("COURTLISTENER_TOKEN")
    if not token:
        return {}

    try:
        resp = requests.get(
            f"{base_url}/api/rest/v3/search/",
            params={"q": normalized, "type": "opinion", "page_size": 1},
            headers={"Authorization": f"Token {token}"},
            timeout=5,
        )
        resp.raise_for_status()
        payload = resp.json()
        result = (payload.get("results") or [{}])[0]
        decision_date = result.get("date_filed")
        year = int(decision_date.split("-")[0]) if decision_date else None
        return {
            "verified": bool(result.get("absolute_url")),
            "source": "courtlistener",
            "method": "courtlistener_api",
            "treatment": "positive" if result.get("absolute_url") else "unknown",
            "treatment_basis": "courtlistener_search",
            "year": year,
            "notes": [f"CL hit: {result.get('absolute_url')}"] if result.get("absolute_url") else [],
        }
    except Exception:
        return {
            "verified": False,
            "source": "courtlistener",
            "method": "courtlistener_api",
            "treatment": "unknown",
            "treatment_basis": "error",
        }


def remote_lookup_status() -> Optional[str]:
    """Return a human-readable reason if remote lookup is disabled.

    This is used to surface environment gaps (missing requests or token)
    into the verification summary for debugging and operator visibility.
    """

    if not requests:
        return "requests_not_available"
    if not os.getenv("COURTLISTENER_TOKEN"):
        return "missing_courtlistener_token"
    return None


def lookup_citation(normalized: str) -> Dict[str, Any]:
    """Lookup a citation using CourtListener when available with heuristic fallback."""

    remote = _remote_lookup(normalized)
    if remote:
        return remote

    current_year = datetime.utcnow().year
    year_match = re.search(r"(18|19|20)\d{2}", normalized)
    year = int(year_match.group(0)) if year_match else None
    reporter_match = re.search(r"\b(u\.s\.|f\.?\d?d|s\.ct\.|c\.f\.r\.|u\.s\.c\.)\b", normalized)

    implausible = False
    if year and year > current_year:
        implausible = True
    if re.search(r"\b\d{4,}\s+u\.s\.", normalized):
        implausible = True

    return {
        "verified": bool(reporter_match) and not implausible,
        "source": "courtlistener",
        "method": "heuristic",
        "treatment": "positive" if not implausible and reporter_match else "unknown",
        "treatment_basis": "heuristic",
        "year": year,
        "veto": implausible,
    }


def verify_citations(
    citations: List[str], lookup_fn: Callable[[str], Dict[str, Any]] | None = None
) -> Dict[str, Any]:
    """Verify citations through normalization and lookup.

    Returns per-citation verification plus aggregate counts and veto signals.
    """

    results: List[Dict[str, Any]] = []
    lookup_fn = lookup_fn or lookup_citation
    veto_flags: List[str] = []
    remote_status = remote_lookup_status()
    for citation in citations:
        normalized = normalize_citation(citation)
        metadata = lookup_fn(normalized) or {}
        verified = bool(metadata.get("verified"))
        treatment = metadata.get("treatment", "unknown")
        treatment_basis = metadata.get("treatment_basis", "heuristic")
        if metadata.get("veto"):
            veto_flags.append(citation)

        method = metadata.get("method", "heuristic")
        recommend_citator = not verified or treatment_basis == "heuristic"

        results.append(
            {
                "citation": citation,
                "normalized": normalized,
                "verified": verified,
                "source": metadata.get("source", "courtlistener"),
                "method": method,
                "treatment": treatment,
                "treatment_basis": treatment_basis,
                "notes": metadata.get("notes", []),
                "year": metadata.get("year"),
                "professional_citator_recommended": recommend_citator,
            }
        )

    verified_count = len([r for r in results if r["verified"]])
    unverified_count = len(results) - verified_count
    professional_citator_recommended = any(r.get("professional_citator_recommended") for r in results)
    used_remote = any(r.get("method") == "courtlistener_api" for r in results)
    return {
        "results": results,
        "verified_count": verified_count,
        "unverified_count": unverified_count,
        "veto_flags": veto_flags,
        "professional_citator_recommended": professional_citator_recommended,
        "used_remote": used_remote,
        "remote_status": remote_status,
    }
