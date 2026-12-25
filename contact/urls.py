from django.urls import path

from . import views

app_name = "contact"

urlpatterns = [
    path("contact/submit/", views.contact_submit, name="contact-submit"),
    path("contact/thanks/", views.contact_thanks, name="contact-thanks"),
]
