from django.urls import path

from .views import (
    AgentBalanceView,
    AgentDealCreateView,
    AgentDealDetailView,
    AgentDealListView,
    AgentListingCalendarView,
    AgentListingDetailView,
    OwnerDealDetailView,
    OwnerDealListView,
    OwnerConfirmDealView,
    OwnerListingCalendarView,
    OwnerRejectDealView,
)

urlpatterns = [
    path('agent/listings/<slug:slug>', AgentListingDetailView.as_view(), name='agent-listing-detail'),
    path('agent/listings/<slug:slug>/calendar', AgentListingCalendarView.as_view(), name='agent-listing-calendar'),
    path('agent/bookings/create', AgentDealCreateView.as_view(), name='agent-deal-create'),
    path('agent/bookings', AgentDealListView.as_view(), name='agent-deal-list'),
    path('agent/bookings/<int:deal_id>', AgentDealDetailView.as_view(), name='agent-deal-detail'),
    path('agent/balance', AgentBalanceView.as_view(), name='agent-balance'),
    path('owner/listings/<slug:slug>/calendar', OwnerListingCalendarView.as_view(), name='owner-listing-calendar'),
    path('owner/deals', OwnerDealListView.as_view(), name='owner-deal-list'),
    path('owner/deals/<int:deal_id>', OwnerDealDetailView.as_view(), name='owner-deal-detail'),
    path('owner/deals/<int:deal_id>/confirm', OwnerConfirmDealView.as_view(), name='owner-confirm-deal'),
    path('owner/deals/<int:deal_id>/reject', OwnerRejectDealView.as_view(), name='owner-reject-deal'),
]
