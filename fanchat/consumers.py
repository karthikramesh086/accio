from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.db import database_sync_to_async

from matches.models import Match
from .models import ChatMessage
from .services import process_chat_message, chat_group_name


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

        self.room_group_name = chat_group_name(self.match_id)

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

        await self.send_json({
            'type': 'history',
            'messages': await self.get_history()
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

        message = content.get(
            'message',
            content.get('text', '')
        )

        data, error, status_code = await self.process_message(message)

        if error:

            await self.send_json({
                'type': 'error',
                'message': error,
                'status': status_code
            })

            return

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
    def process_message(self, message):

        return process_chat_message(
            self.user,
            self.match_id,
            message
        )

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