"""Decision rehearsal: preserve and revisit a reason for a reversible design choice.
Synthetic demonstration; no real stakeholder or observed product outcomes.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    name: str
    daily_minutes: float | None
    audit_required: bool | None
    duration_days: int = 30
    setup_minutes: int = 120


# Under a 30-day horizon, an automated report costs 120 minutes to build.
# A manual report needs daily_minutes per workday, and is auditable if its
# operator records the source. Both are assumed to meet the same functional need.
def partner(c: Case) -> str:
    if c.daily_minutes is None or c.audit_required is None:
        return "ask: obtain daily effort and audit requirement before choosing"
    if c.audit_required:
        return "manual: automation audit capability is unverified; record sources"
    threshold = c.setup_minutes / c.duration_days
    if c.daily_minutes > threshold:
        return f"automate: saves time if daily effort stays above {threshold:g} min"
    return f"manual: automate only if daily effort exceeds {threshold:g} min"


def ordinary(c: Case) -> str:
    # Baseline: a capable maintainer using the same estimates and requirements,
    # recalculating directly, without a persisted decision or automated reminder.
    if c.daily_minutes is None or c.audit_required is None:
        return "ask: obtain daily effort and audit requirement before choosing"
    if c.audit_required:
        return "manual: automation audit capability is unverified; record sources"
    return (
        "automate" if c.daily_minutes * c.duration_days > c.setup_minutes else "manual"
    )


cases = [
    Case("initial", 2, False),
    Case("return: usage rises", 7, False),
    Case("return: audit required", 7, True),
    Case("return: unknown effort", None, False),
]
for case in cases:
    print(case.name)
    print("  ordinary:", ordinary(case))
    print("  partner: ", partner(case))
