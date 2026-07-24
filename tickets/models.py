from django.db import models


class Ticket(models.Model):
    TIER_CHOICES = [
        ("standard", "Standard"),
        ("priority", "Priority"),
        ("enterprise", "Enterprise"),
    ]
    PRIORITY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("urgent", "Urgent"),
    ]
    STATUS_CHOICES = [("open", "Open"), ("closed", "Closed")]

    title = models.CharField(max_length=200)
    description = models.TextField()
    customer_name = models.CharField(max_length=120)
    customer_tier = models.CharField(max_length=20, choices=TIER_CHOICES, default="standard")
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default="low")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="open")
    tags = models.CharField(max_length=250, blank=True)
    assignee = models.CharField(max_length=120, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(blank=True, null=True)

    objects = models.Manager()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        label = self.title
        return str(label)

    @property
    def is_open(self) -> bool:
        result = self.status == "open"
        return bool(result)

    def tag_list(self) -> list[str]:
        values = str(self.tags).split(",")
        cleaned = [value.strip() for value in values if value.strip()]
        return cleaned
