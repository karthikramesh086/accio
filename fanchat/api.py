from django.shortcuts import get_object_or_404
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from matches.models import Match
from .services import process_chat_message, chat_group_name


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def chat_api(request, match_id):

    match = get_object_or_404(Match, pk=match_id)

    data, error, status_code = process_chat_message(
        request.user,
        match.id,
        request.data.get('text', '')
    )

    if error:
        return Response({'error': error}, status=status_code)

    channel_layer = get_channel_layer()

    async_to_sync(channel_layer.group_send)(
        chat_group_name(match.id),
        {
            'type': 'chat_message',
            'data': data
        }
    )

    return Response(data, status=201)
