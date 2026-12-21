from django.db import models
from django.conf import settings
from matches.models import Match


class ChatMessage(models.Model):

    match = models.ForeignKey(
        Match,
        on_delete=models.CASCADE,
        related_name='chat_messages'
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='chat_messages'
    )

    message = models.CharField(max_length=500)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:

        ordering = ['created_at', 'id']

        indexes = [
            models.Index(
                fields=['match', 'created_at']
            )
        ]

    def __str__(self):

        return f'{self.user.email}: {self.message[:50]}'