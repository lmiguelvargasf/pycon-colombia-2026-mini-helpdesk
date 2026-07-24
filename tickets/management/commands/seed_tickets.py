from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from tickets.models import Ticket

SAMPLE_TICKETS = [
    {"title": "Checkout terminals losing connection", "description": "Three registers drop offline during the lunch rush and need a stable connection.", "customer_name": "Northstar Market", "customer_tier": "enterprise", "priority": "urgent", "status": "open", "tags": "outage, retail", "assignee": "Maya Chen", "age": 5},
    {"title": "Invoice shows duplicate support charge", "description": "June's statement includes the support plan twice.", "customer_name": "Goodfield Studio", "customer_tier": "priority", "priority": "high", "status": "open", "tags": "billing", "assignee": "Leo Park", "age": 28},
    {"title": "New teammate cannot join workspace", "description": "The invite link reports that it has already expired.", "customer_name": "Aperture Legal", "customer_tier": "standard", "priority": "medium", "status": "open", "tags": "access", "assignee": "", "age": 11},
    {"title": "Security alert needs review", "description": "An administrator received an unfamiliar sign-in notification.", "customer_name": "Summit Logistics", "customer_tier": "enterprise", "priority": "urgent", "status": "open", "tags": "security, vip", "assignee": "Nora Singh", "age": 2},
    {"title": "CSV export missing accented names", "description": "Contacts with accented characters are blank in the weekly export.", "customer_name": "Casa Rivera", "customer_tier": "priority", "priority": "high", "status": "open", "tags": "export, data", "assignee": "Leo Park", "age": 54},
    {"title": "Update billing contact", "description": "Please make the finance lead the primary billing contact.", "customer_name": "Tidal Works", "customer_tier": "standard", "priority": "low", "status": "closed", "tags": "billing", "assignee": "Maya Chen", "age": 90},
    {"title": "Dashboard logo appears stretched", "description": "The uploaded brand mark is distorted in the navigation bar.", "customer_name": "Bramble Coffee", "customer_tier": "standard", "priority": "low", "status": "closed", "tags": "display", "assignee": "Nora Singh", "age": 120},
    {"title": "Priority onboarding session", "description": "Coordinate a walkthrough for the operations team before launch.", "customer_name": "Atlas Fabrication", "customer_tier": "priority", "priority": "medium", "status": "open", "tags": "onboarding", "assignee": "", "age": 18},
]


class Command(BaseCommand):
    help = "Create a small set of sample helpdesk tickets"

    def handle(self, *args, **options):
        created_count = 0
        now = timezone.now()
        for item in SAMPLE_TICKETS:
            values = item.copy()
            age = int(values.pop("age"))
            title = str(values.pop("title"))
            ticket, created = Ticket.objects.get_or_create(title=title, defaults=values)
            if created:
                created_at = now - timedelta(hours=age)
                closed_at = now - timedelta(hours=age - 4) if ticket.status == "closed" else None
                Ticket.objects.filter(pk=ticket.pk).update(created_at=created_at, closed_at=closed_at)
                created_count = created_count + 1
        self.stdout.write(
            self.style.SUCCESS(
                f"Created {created_count} sample tickets. {len(SAMPLE_TICKETS) - created_count} already existed."
            )
        )
