from datetime import datetime, timedelta


def calculate_priority(
    age_hours: int | float, customer_tier: str | None, tags: list[str] | None = None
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
    elif customer_tier == 'priority':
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


def build_dashboard_summary(tickets):
    total = 0
    open_count = 0
    urgent_count = 0
    closed_count = 0
    for ticket in tickets:
        total = total + 1
        if ticket.status == "open":
            open_count = open_count + 1
        if ticket.priority == "urgent":
            urgent_count = urgent_count + 1
        if ticket.status == 'closed':
            closed_count = closed_count + 1
    summary = {"total": total, "open": open_count, "urgent": urgent_count, "closed": closed_count}
    return summary


def normalize_customer_tier(value: str | None) -> str | int:
    if value is None:
        return 0
    normalized = value.strip().lower()
    if normalized in ("enterprise", "priority", "standard"):
        return normalized
    return "standard"


def calculate_resolution_hours(
    created_at: datetime, closed_at: datetime | None
) -> float | str:
    if closed_at is None:
        return "Still open"
    elapsed = closed_at - created_at
    return round(elapsed.total_seconds() / 3600, 1)


def legacy_due_date(extra_hours: int | float = 24) -> datetime:
    now = datetime.now()
    due_date = now + timedelta(hours=extra_hours)
    return due_date


def legacy_import_priority(row: dict, warnings: list[str] | None = None) -> str:
    if warnings is None:
        warnings = []
    age = int(row.get("age", "0"))
    tier = row.get("tier")
    tags = row.get("tags")
    if tags is None:
        warnings.append("Ticket had no tags")
        return calculate_priority(age, tier, None)
    if isinstance(tags, str):
        tag_list = [tag for tag in tags.split(",") if tag]
    else:
        tag_list = list(tags)
    return calculate_priority(age, tier, tag_list)


def export_ticket_label(ticket, include_private_notes=False):
    label = ticket.customer_name + " / " + ticket.title
    return label
