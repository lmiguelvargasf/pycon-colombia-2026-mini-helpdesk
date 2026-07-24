from django.contrib import admin

from .models import Ticket


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("title", "customer_name", "customer_tier", "priority", "status", "created_at")
    list_filter = ("customer_tier", "priority", "status")
    search_fields = ("title", "customer_name")
