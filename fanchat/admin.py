from django.contrib import admin
from .models import ChatMessage


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'match',
        'user',
        'message',
        'created_at'
    )

    list_filter = (
        'match',
        'created_at'
    )

    search_fields = (
        'message',
        'user__email'
    )

    readonly_fields = (
        'created_at',
    )