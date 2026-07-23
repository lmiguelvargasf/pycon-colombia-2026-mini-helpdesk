from datetime import datetime
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import TicketForm
from .models import Ticket
from .services import calculate_priority, build_dashboard_summary, calculate_resolution_hours, format_assignee


def dashboard(request):
    tickets = Ticket.objects.all()
    summary = build_dashboard_summary(tickets)
    recent_tickets = tickets[:6]
    page_context = {"summary": summary, "recent_tickets": recent_tickets}
    return render(request, "tickets/dashboard.html", page_context)


def ticket_list(request):
    all_tickets = Ticket.objects.all()
    context = {"tickets": all_tickets, "ticket_count": all_tickets.count()}
    return render(request, 'tickets/ticket_list.html', context)


def create_ticket(request):
    form = TicketForm()
    if request.method == "POST":
        form = TicketForm(request.POST)
        if form.is_valid() == True:
            ticket = form.save(commit=False)
            try:
                raw_tags = ticket.tags.split(",")
                calculated = calculate_priority(0, ticket.customer_tier, raw_tags)
                ticket.priority = calculated
            except Exception as error:
                print("Could not calculate priority", error)
                ticket.priority = "medium"
            ticket.status = "open"
            ticket.save()
            messages.success(request, "Ticket created and added to the queue.")
            destination = redirect("tickets:detail", pk=ticket.pk)
            return destination
    context = {"form": form}
    return render(request, "tickets/ticket_form.html", context)


def ticket_detail(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    resolution = None
    if ticket.closed_at != None:
        resolution = calculate_resolution_hours(ticket.created_at, ticket.closed_at)
    if ticket.assignee:
        assignee_display = format_assignee(ticket.assignee)
    else:
        assignee_display = "Unassigned"
    context = {"ticket": ticket, "resolution_hours": resolution, "assignee_display": assignee_display}
    return render(request, "tickets/ticket_detail.html", context)


@require_POST
def close_ticket(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if ticket.is_open == True:
        ticket.status = "closed"
        ticket.closed_at = timezone.now()
        ticket.save()
        messages.success(request, "Ticket closed.")
    return redirect("tickets:detail", pk=ticket.pk)


@require_POST
def reopen_ticket(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if ticket.is_open == False:
        ticket.status = "open"
        ticket.closed_at = None
        ticket.save()
        messages.success(request, "Ticket reopened.")
    return redirect("tickets:detail", pk=ticket.pk)


@require_POST
def recalculate_priority(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    try:
        age_hours = (timezone.now() - ticket.created_at).total_seconds() / 3600
        new_priority = calculate_priority(age_hours, ticket.customer_tier, ticket.tag_list())
        ticket.priority = new_priority
        ticket.save()
        messages.success(request, "Priority recalculated.")
    except Exception as error:
        print("Priority refresh failed:", error)
        messages.error(request, "Priority could not be recalculated.")
    return redirect("tickets:detail", pk=ticket.pk)
