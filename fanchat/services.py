import os
import hashlib
import redis

from uuid import uuid4
from .models import ChatMessage
from ai_features.gemini_service import moderate_message


RATE_LIMIT_SCRIPT = """
local current = redis.call('TIME')
local now = tonumber(current[1]) * 1000000 + tonumber(current[2])

redis.call('ZREMRANGEBYSCORE', KEYS[1], 0, now - 10000000)

if redis.call('ZCARD', KEYS[1]) >= 5 then
    return 0
end

redis.call('ZADD', KEYS[1], now, ARGV[1])
redis.call('EXPIRE', KEYS[1], 11)

return 1
"""


def chat_group_name(match_id):
    room_hash = hashlib.sha256(
        match_id.encode()
    ).hexdigest()

    return f'chat_{room_hash}'


def process_chat_message(user, match_id, message):

    if not isinstance(message, str):
        return None, 'Invalid message.', 400

    message = message.strip()

    if not message or len(message) > 500:
        return None, 'Message must contain 1 to 500 characters.', 400

    try:
        client = redis.Redis.from_url(
            os.environ['REDIS_URL'],
            socket_connect_timeout=2,
            socket_timeout=2
        )

        allowed = client.eval(
            RATE_LIMIT_SCRIPT,
            1,
            f'chat-rate:{user.pk}',
            str(uuid4())
        )

    except Exception:
        return None, 'Chat temporarily unavailable.', 503

    if not allowed:
        return None, 'Maximum five messages per ten seconds.', 429

    moderation = moderate_message(message)

    if moderation is None:
        return None, 'AI moderation temporarily unavailable.', 503

    if moderation is False:
        return None, 'Message rejected by AI moderation.', 422

    chat = ChatMessage.objects.create(
        match_id=match_id,
        user=user,
        message=message
    )

    data = {
        'id': chat.id,
        'user_id': user.id,
        'username': user.name or user.username,
        'message': chat.message,
        'timestamp': chat.created_at.isoformat()
    }

    return data, None, 201

