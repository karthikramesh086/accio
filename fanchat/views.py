from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required

from matches.models import Match


@login_required(login_url='login_page')
def chat_room(request, match_id):

    match = get_object_or_404(
        Match,
        pk=match_id
    )

    return render(
        request,
        'fanchat/chat.html',
        {
            'match': match
        }
    )