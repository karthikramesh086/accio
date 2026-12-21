from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class RegisterForm(UserCreationForm):

    name = forms.CharField(max_length=150)
    email = forms.EmailField()

    class Meta:
        model = User
        fields = [
            'name',
            'email',
            'password1',
            'password2'
        ]

    def clean_email(self):

        email = self.cleaned_data['email'].lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'This email is already registered.'
            )

        if User.objects.filter(username=email).exists():
            raise forms.ValidationError(
                'This email is already in use.'
            )

        if len(email) > 150:
            raise forms.ValidationError(
                'Email must not exceed 150 characters.'
            )

        return email

    def save(self, commit=True):

        user = super().save(commit=False)

        user.username = self.cleaned_data['email']
        user.email = self.cleaned_data['email']
        user.name = self.cleaned_data['name']
        user.role = 'fan'

        if commit:
            user.save()

        return user


class LoginForm(forms.Form):

    email = forms.EmailField()

    password = forms.CharField(
        widget=forms.PasswordInput
    )