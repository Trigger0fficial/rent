from django.urls import path

from .views import (
    AgentGeoReverseView,
    AgentGeoSearchView,
    OwnerBranchListCreateView,
    OwnerGeoReverseView,
    OwnerGeoSearchView,
)

urlpatterns = [
    path('owner/branches', OwnerBranchListCreateView.as_view(), name='owner-branches'),
    path('owner/geo/search', OwnerGeoSearchView.as_view(), name='owner-geo-search'),
    path('owner/geo/reverse', OwnerGeoReverseView.as_view(), name='owner-geo-reverse'),
    path('agent/geo/search', AgentGeoSearchView.as_view(), name='agent-geo-search'),
    path('agent/geo/reverse', AgentGeoReverseView.as_view(), name='agent-geo-reverse'),
]
