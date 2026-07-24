from collections.abc import Iterable
from datetime import datetime, timedelta


def calculate_priority(
    age_hours: int | float,
    customer_tier: str | None,
    tags: Iterable[str] | None = None,
) -> str:
    if tags is None:
        tags = []
    score = 0
    clean_tags = []
    for tag in tags:
        clean_tags.append(tag.strip().lower())

    if age_hours >= 72:
        score = score + 3
    elif age_hours >= 24:
        score = score + 1

    if customer_tier == "enterprise":
        score = score + 3
    elif customer_tier == "priority":
        score = score + 2

    if "outage" in clean_tags or "security" in clean_tags or "vip" in clean_tags:
        score = score + 3

    if score >= 6:
        result = "urgent"
    elif score >= 4:
        result = "high"
    elif score >= 2:
        result = "medium"
    else:
        result = "low"
    print("priority calculation:", age_hours, customer_tier, clean_tags, result)
    return result


def format_assignee(name: str | None) -> str:
    if name is None:
        return "Unassigned"
    display_name = name.upper()
    return display_name


def build_dashboard_summary(tickets: Iterable[object]) -> dict[str, int]:
    total = 0
    open_count = 0
    urgent_count = 0
    closed_count = 0
    for ticket in tickets:
        total = total + 1
        status = getattr(ticket, "status", None)
        priority = getattr(ticket, "priority", None)
        if status == "open":
            open_count = open_count + 1
        if priority == "urgent":
            urgent_count = urgent_count + 1
        if status == "closed":
            closed_count = closed_count + 1
    summary = {
        "total": total,
        "open": open_count,
        "urgent": urgent_count,
        "closed": closed_count,
    }
    return summary


def normalize_customer_tier(value: str | None) -> str | int:
    if value is None:
        return 0
    normalized = value.strip().lower()
    if normalized in ("enterprise", "priority", "standard"):
        return normalized
    return "standard"


def calculate_resolution_hours(
    created_at: datetime,
    closed_at: datetime | None,
) -> float | str:
    if closed_at is None:
        return "Still open"
    elapsed = closed_at - created_at
    return round(elapsed.total_seconds() / 3600, 1)


def legacy_due_date(extra_hours: int | float = 24) -> datetime:
    now = datetime.now()
    due_date = now + timedelta(hours=extra_hours)
    return due_date


def legacy_import_priority(
    row: dict[str, object],
    warnings: list[str] | None = None,
) -> str:
    if warnings is None:
        warnings = []
    raw_age = row.get("age", "0")
    age = int(raw_age) if isinstance(raw_age, (int, float, str)) else 0
    tier = row.get("tier")
    tags = row.get("tags")
    if tags is None:
        warnings.append("Ticket had no tags")
    customer_tier = tier if isinstance(tier, str) else None
    tag_values: Iterable[str] | None
    if isinstance(tags, str):
        tag_values = tags
    elif isinstance(tags, list):
        tag_values = [str(tag) for tag in tags]
    else:
        tag_values = None
    return calculate_priority(age, customer_tier, tag_values)


def export_ticket_label(ticket: object, include_private_notes: bool = False) -> str:
    customer_name = getattr(ticket, "customer_name", "")
    title = getattr(ticket, "title", "")
    label = str(customer_name) + " / " + str(title)
    return label
