from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from matches.models import Match

from .models import ChatMessage


class FanChatTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username='fan@example.com',
            email='fan@example.com',
            name='Cricket Fan',
            password='SecureFan@12345'
        )

        self.match = Match.objects.create(
            id='test-match',
            team_a='India',
            team_b='Australia',
            venue='Mumbai'
        )


    def test_message_storage(self):

        message = ChatMessage.objects.create(
            match=self.match,
            user=self.user,
            message='Come on India!'
        )

        self.assertEqual(
            message.message,
            'Come on India!'
        )

        self.assertEqual(
            self.match.chat_messages.count(),
            1
        )


    def test_guest_cannot_access_chat(self):

        response = self.client.get(
            reverse(
                'chat_room',
                args=[self.match.id]
            )
        )

        self.assertEqual(
            response.status_code,
            302
        )


    def test_authenticated_user_can_access_chat(self):

        self.client.force_login(self.user)

        response = self.client.get(
            reverse(
                'chat_room',
                args=[self.match.id]
            )
        )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertContains(
            response,
            'Live Fan Chat'
        )


    def test_invalid_match(self):

        self.client.force_login(self.user)

        response = self.client.get(
            reverse(
                'chat_room',
                args=['invalid-match']
            )
        )

        self.assertEqual(
            response.status_code,
            404
        )