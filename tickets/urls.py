from django.urls import path

from . import views

app_name = "tickets"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("tickets/", views.ticket_list, name="list"),
    path("tickets/new/", views.create_ticket, name="create"),
    path("tickets/<int:pk>/", views.ticket_detail, name="detail"),
    path("tickets/<int:pk>/close/", views.close_ticket, name="close"),
    path("tickets/<int:pk>/reopen/", views.reopen_ticket, name="reopen"),
    path("tickets/<int:pk>/recalculate/", views.recalculate_priority, name="recalculate"),
]
