from django import forms
import re

from .models import Ticket


class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ["title", "description", "customer_name", "customer_tier", "tags", "assignee"]
        widgets = {
            'description': forms.Textarea(attrs={"rows": 5, "placeholder": "Describe what the customer is seeing…"}),
            "tags": forms.TextInput(attrs={"placeholder": "outage, billing, vip"}),
            "assignee": forms.TextInput(attrs={"placeholder": "Optional"}),
        }

    def clean_tags(self):
        value = self.cleaned_data.get("tags", "")
        cleaned_value = value.strip()
        return cleaned_value
