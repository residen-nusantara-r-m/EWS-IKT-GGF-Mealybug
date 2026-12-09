"""Validation for Supervisor ACC / Rejection decisions."""
from typing import Dict, List, Tuple
from app.http.middleware.security_shield import sanitize_text


def validate_approval_payload(data: Dict) -> Tuple[bool, Dict, List[str]]:
    errors: List[str] = []
    decision = sanitize_text(data.get("decision", ""), 20).lower()
    review_note = sanitize_text(data.get("review_note", ""), 300)

    if decision not in ("approved", "rejected"):
        errors.append("Keputusan harus 'approved' (ACC) atau 'rejected' (Minta Revisi).")
    if decision == "rejected" and len(review_note) < 5:
        errors.append("Catatan revisi wajib diisi (minimal 5 karakter) saat menolak pengamatan.")

    return (len(errors) == 0), {"decision": decision, "review_note": review_note}, errors
