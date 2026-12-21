import hashlib
import time

from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.db import database_sync_to_async

from matches.models import Match
from .models import ChatMessage


class ChatConsumer(AsyncJsonWebsocketConsumer):

    async def connect(self):

        self.joined = False

        self.user = self.scope['user']

        if not self.user.is_authenticated:

            await self.close(code=4401)
            return

        self.match_id = self.scope['url_route']['kwargs']['match_id']

        if not await self.match_exists():

            await self.close(code=4404)
            return

        room_hash = hashlib.sha256(
            self.match_id.encode()
        ).hexdigest()

        self.room_group_name = f'chat_{room_hash}'

        self.last_message_time = 0

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        self.joined = True

        await self.accept()

        await self.send_json({
            'type': 'connection',
            'message': 'Connected to fan chat'
        })

        history = await self.get_history()

        await self.send_json({
            'type': 'history',
            'messages': history
        })


    async def disconnect(self, close_code):

        if getattr(self, 'joined', False):

            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )


    async def receive_json(self, content, **kwargs):

        if not isinstance(content, dict):
            return

        message = content.get('message', '')

        if not isinstance(message, str):
            return

        message = message.strip()

        if not message:

            await self.send_json({
                'type': 'error',
                'message': 'Message cannot be empty.'
            })

            return

        if len(message) > 500:

            await self.send_json({
                'type': 'error',
                'message': 'Maximum 500 characters allowed.'
            })

            return

        current_time = time.monotonic()

        if current_time - self.last_message_time < 1:

            await self.send_json({
                'type': 'error',
                'message': 'Please wait before sending another message.'
            })

            return

        self.last_message_time = current_time

        data = await self.save_message(message)

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'data': data
            }
        )


    async def chat_message(self, event):

        await self.send_json({
            'type': 'message',
            **event['data']
        })


    @database_sync_to_async
    def match_exists(self):

        return Match.objects.filter(
            pk=self.match_id
        ).exists()


    @database_sync_to_async
    def save_message(self, message):

        chat = ChatMessage.objects.create(
            match_id=self.match_id,
            user_id=self.user.id,
            message=message
        )

        return {
            'id': chat.id,
            'user_id': self.user.id,
            'username': self.user.name or self.user.username,
            'message': chat.message,
            'timestamp': chat.created_at.isoformat()
        }


    @database_sync_to_async
    def get_history(self):

        messages = list(
            ChatMessage.objects.filter(
                match_id=self.match_id
            ).select_related('user').order_by(
                '-created_at', '-id'
            )[:50]
        )

        messages.reverse()

        return [
            {
                'id': chat.id,
                'user_id': chat.user_id,
                'username': chat.user.name or chat.user.username,
                'message': chat.message,
                'timestamp': chat.created_at.isoformat()
            }
            for chat in messages
        ]