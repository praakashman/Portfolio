"""Form layer — declarative validation for the contact workflow.

Mirrors the client-side rules exactly (name 2–80, valid email, known topic,
message 20–1500) with the same error strings, so the API contract stays
identical no matter which side catches the problem first. The honeypot field
is accepted but never validated — the view decides what a filled honeypot means.
"""
from django import forms
from django.core.validators import RegexValidator

from .models import ContactMessage

# Same pattern the JS engine enforces before posting.
EMAIL_RE = r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$"

NAME_ERROR = "Please give your name (2–80 characters)."
EMAIL_ERROR = "That email doesn’t look right."
TOPIC_ERROR = "Please choose a topic."
MESSAGE_ERROR = "A message needs 20–1500 characters."


class ContactForm(forms.Form):
    name = forms.CharField(
        min_length=2, max_length=80,
        error_messages={"min_length": NAME_ERROR, "max_length": NAME_ERROR, "required": NAME_ERROR},
    )
    email = forms.CharField(
        max_length=120,
        validators=[RegexValidator(EMAIL_RE, EMAIL_ERROR)],
        error_messages={"required": EMAIL_ERROR},
    )
    topic = forms.ChoiceField(
        choices=ContactMessage.TOPICS,
        error_messages={"invalid_choice": TOPIC_ERROR, "required": TOPIC_ERROR},
    )
    message = forms.CharField(
        min_length=20, max_length=1500,
        error_messages={"min_length": MESSAGE_ERROR, "max_length": MESSAGE_ERROR, "required": MESSAGE_ERROR},
    )
    # Honeypot: invisible on the page; bots fill it, humans never do.
    company_website = forms.CharField(required=False, widget=forms.HiddenInput)

    def field_errors(self):
        """Flat {field: first message} — the shape the JSON contract returns."""
        return {field: errors[0] for field, errors in self.errors.items()}
