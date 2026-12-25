from django.db import models


class ContactMessage(models.Model):
    """Every accepted message from the contact form, reviewable in the admin."""

    TOPICS = [
        ("Opportunity / internship", "Opportunity / internship"),
        ("Collaboration", "Collaboration"),
        ("Writing feedback", "Writing feedback"),
        ("Other", "Other"),
    ]

    name = models.CharField(max_length=80)
    email = models.EmailField(max_length=120)
    topic = models.CharField(max_length=40, choices=TOPICS)
    message = models.TextField(max_length=1500)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = verbose_name_plural = "contact messages"

    def __str__(self):
        return f"{self.name} — {self.topic} ({self.created_at:%Y-%m-%d %H:%M})"
