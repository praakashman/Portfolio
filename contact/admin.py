from django.contrib import admin

from .models import ContactMessage


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ["created_at", "name", "email", "topic", "short_message", "ip_address"]
    list_filter = ["topic", "created_at"]
    search_fields = ["name", "email", "message", "ip_address"]
    readonly_fields = ["name", "email", "topic", "message", "ip_address", "user_agent", "created_at"]
    date_hierarchy = "created_at"

    @admin.display(description="message")
    def short_message(self, obj):
        text = obj.message.replace("\n", " ")
        return (text[:70] + "…") if len(text) > 70 else text

    def has_add_permission(self, request):
        return False  # messages only arrive through the form

    def has_change_permission(self, request, obj=None):
        return False  # read-only archive
