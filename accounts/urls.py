from django.urls import path

from .views import (
    SignupView,
    LoginView,
    register_page,
    login_page,
    logout_page,
    dashboard
)


urlpatterns = [

    # Existing API routes

    path('signup', SignupView.as_view(), name='signup'),

    path('login', LoginView.as_view(), name='login'),

    # Website routes

    path('register/', register_page, name='register_page'),

    path('signin/', login_page, name='login_page'),

    path('logout/', logout_page, name='logout_page'),

    path('dashboard/', dashboard, name='dashboard'),

]