from django.urls import path

from .views import (
    AgentChangePasswordView,
    AgentChangePhoneView,
    AgentMeView,
    LoginView,
    OwnerAccountOverviewView,
    OwnerChangePasswordView,
    OwnerChangePhoneView,
    OwnerMeView,
    RegisterView,
)

urlpatterns = [
    path('register', RegisterView.as_view(), name='auth-register'),
    path('login', LoginView.as_view(), name='auth-login'),
    path('owner/me', OwnerMeView.as_view(), name='owner-me'),
    path('owner/account-overview', OwnerAccountOverviewView.as_view(), name='owner-account-overview'),
    path('owner/change-phone', OwnerChangePhoneView.as_view(), name='owner-change-phone'),
    path('owner/change-password', OwnerChangePasswordView.as_view(), name='owner-change-password'),
    path('agent/me', AgentMeView.as_view(), name='agent-me'),
    path('agent/change-phone', AgentChangePhoneView.as_view(), name='agent-change-phone'),
    path('agent/change-password', AgentChangePasswordView.as_view(), name='agent-change-password'),
]
