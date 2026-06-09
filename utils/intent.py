"""
utils/intent.py
Classifies a user query into one of: 'pdf', 'college', 'generator'.
"""
from utils.cache import timed_cache

# ── Keyword banks ─────────────────────────────────────────────────────────────
_PDF_KEYWORDS = frozenset([
    "question paper", "previous year", "last year", "sample paper",
    "model paper", "pyq", "prev paper", "exam paper", "old paper",
    "previous paper", "last sem paper", "pdf",
])

_COLLEGE_KEYWORDS = frozenset([
    # General
    "college", "institute", "campus", "location", "address",
    # Fees
    "fees", "fee", "scholarship", "refund", "admission fee",
    "hostel fee", "exam fee", "transport fee",
    # Admission
    "admission", "apply", "application", "eligibility", "documents",
    "counselling", "registration", "entrance", "cutoff", "seat", "seat allotment",
    # Academics
    "course", "courses", "program", "degree", "stream", "department",
    "faculty", "teacher", "hod", "syllabus", "curriculum", "subjects",
    "module", "semester", "exam", "examination", "paper pattern",
    # Student life
    "hostel", "mess", "food", "canteen", "wifi", "library", "sports",
    "lab", "computer lab", "classroom", "attendance", "uniform", "rules", "timing",
    # Infrastructure
    "building", "labs", "transport", "bus", "parking", "medical", "security",
    # Placement
    "placement", "placements", "package", "internship", "companies",
    "recruiters", "average package",
    # Seats
    "intake", "capacity", "strength",
    # Contact
    "phone", "email", "contact", "helpline", "office", "principal", "director",
    # Events
    "fest", "events", "seminar", "workshop", "orientation",
])

IntentType = str  # Literal["pdf", "college", "generator"]


@timed_cache(ttl_seconds=600)
def detect_intent(text: str) -> IntentType:
    """
    Return one of 'pdf', 'college', or 'generator' based on keywords.
    Falls back to 'generator' when no match is found.
    """
    if not text or not text.strip():
        return "generator"

    q = text.lower()

    if any(kw in q for kw in _PDF_KEYWORDS):
        return "pdf"
    if any(kw in q for kw in _COLLEGE_KEYWORDS):
        return "college"
    return "generator"
