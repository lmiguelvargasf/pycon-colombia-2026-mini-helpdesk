from django.test import TestCase
from django.urls import reverse

from .models import Ticket
from .services import format_assignee


class TicketViewsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.open_ticket = Ticket.objects.create(title="Warehouse scanner offline", description="Scanner 4 cannot connect.", customer_name="Northstar Market", customer_tier="enterprise", priority="urgent", status="open", tags="outage", assignee="Maya Chen")
        cls.closed_ticket = Ticket.objects.create(title="Change billing email", description="Use the new finance inbox.", customer_name="Bramble Coffee", customer_tier="standard", priority="low", status="closed", tags="billing")

    def test_dashboard_shows_ticket_totals(self):
        response = self.client.get(reverse("tickets:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["summary"]["total"], 2)
        self.assertEqual(response.context["summary"]["open"], 1)
        self.assertEqual(response.context["summary"]["urgent"], 1)
        self.assertEqual(response.context["summary"]["closed"], 1)

    def test_ticket_list_shows_main_fields(self):
        response = self.client.get(reverse("tickets:list"))
        self.assertContains(response, "Warehouse scanner offline")
        self.assertContains(response, "Northstar Market")
        self.assertContains(response, "Enterprise")
        self.assertContains(response, "Urgent")

    def test_create_ticket(self):
        response = self.client.post(reverse("tickets:create"), {"title": "Cannot upload receipt", "description": "The upload stops at 90 percent.", "customer_name": "Tidal Works", "customer_tier": "priority", "tags": "billing", "assignee": ""})
        ticket = Ticket.objects.get(title="Cannot upload receipt")
        self.assertRedirects(response, reverse("tickets:detail", args=[ticket.pk]))
        self.assertEqual(ticket.status, "open")

    def test_ticket_detail(self):
        response = self.client.get(reverse("tickets:detail", args=[self.open_ticket.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Scanner 4 cannot connect.")
        self.assertContains(response, "MAYA CHEN")

    def test_close_and_reopen_ticket(self):
        close_response = self.client.post(reverse("tickets:close", args=[self.open_ticket.pk]))
        self.open_ticket.refresh_from_db()
        self.assertRedirects(close_response, reverse("tickets:detail", args=[self.open_ticket.pk]))
        self.assertEqual(self.open_ticket.status, "closed")
        self.assertIsNotNone(self.open_ticket.closed_at)
        self.client.post(reverse("tickets:reopen", args=[self.open_ticket.pk]))
        self.open_ticket.refresh_from_db()
        self.assertEqual(self.open_ticket.status, "open")
        self.assertIsNone(self.open_ticket.closed_at)

    def test_recalculate_priority(self):
        ticket = Ticket.objects.create(title="Production login outage", description="No users can sign in.", customer_name="Summit Logistics", customer_tier="enterprise", priority="low", status="open", tags="outage")
        response = self.client.post(reverse("tickets:recalculate", args=[ticket.pk]))
        ticket.refresh_from_db()
        self.assertRedirects(response, reverse("tickets:detail", args=[ticket.pk]))
        self.assertEqual(ticket.priority, "urgent")

    def test_missing_assignee_is_handled_safely(self):
        ticket = Ticket.objects.create(
            title="Unassigned printer jam",
            description="Lobby printer is jammed.",
            customer_name="Aperture Legal",
            customer_tier="standard",
            priority="medium",
            status="open",
            tags="hardware",
            assignee=None,
        )
        response = self.client.get(reverse("tickets:detail", args=[ticket.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["assignee_display"], "Unassigned")
        self.assertContains(response, "Unassigned")
        self.assertEqual(format_assignee(None), "Unassigned")
