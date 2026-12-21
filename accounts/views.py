from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db import IntegrityError, transaction

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User
from .serializers import SignupSerializer, LoginSerializer
from .forms import RegisterForm, LoginForm

from matches.models import Match


# JWT API Authentication

def auth_response(user):

    refresh = RefreshToken.for_user(user)

    return {
        'token': str(refresh.access_token),
        'refresh': str(refresh),
        'user': {
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'role': user.role
        }
    }


class SignupView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = SignupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()

        return Response(
            auth_response(user),
            status=status.HTTP_201_CREATED
        )


class LoginView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']
        password = serializer.validated_data['password']

        account = User.objects.filter(email=email).first()

        user = authenticate(
            request=request,
            username=account.username if account else email,
            password=password
        )

        if user is None:

            return Response(
                {'error': 'Invalid email or password'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        return Response(auth_response(user))


# Website Authentication

def register_page(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':

        form = RegisterForm(request.POST)

        if form.is_valid():

            try:

                with transaction.atomic():
                    form.save()

            except IntegrityError:

                form.add_error(
                    'email',
                    'Unable to register with this email.'
                )

            else:

                messages.success(
                    request,
                    'Account created successfully. Please login.'
                )

                return redirect('login_page')

    else:

        form = RegisterForm()

    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )


def login_page(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':

        form = LoginForm(request.POST)

        if form.is_valid():

            email = form.cleaned_data['email']
            password = form.cleaned_data['password']

            account = User.objects.filter(
                email__iexact=email
            ).first()

            user = authenticate(
                request,
                username=account.username if account else email,
                password=password
            )

            if user is not None:

                login(request, user)

                messages.success(
                    request,
                    'Login successful.'
                )

                return redirect('dashboard')

            form.add_error(
                None,
                'Invalid email or password.'
            )

    else:

        form = LoginForm()

    return render(
        request,
        'accounts/login.html',
        {'form': form}
    )


@require_POST
def logout_page(request):

    logout(request)

    messages.success(
        request,
        'You have been logged out.'
    )

    return redirect('login_page')


@login_required(login_url='login_page')
def dashboard(request):

    context = {
        'total_matches': Match.objects.count(),

        'live_matches': Match.objects.filter(
            status='live'
        ).count(),

        'completed_matches': Match.objects.filter(
            status='completed'
        ).count(),

        'upcoming_matches': Match.objects.filter(
            status='upcoming'
        ).count(),

        'recent_matches': Match.objects.order_by(
            '-created_at'
        )[:5]
    }

    return render(
        request,
        'accounts/dashboard.html',
        context
    )