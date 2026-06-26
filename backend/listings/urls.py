from django.urls import path

from .views import (
    AgentBookingListingListView,
    ListingImageUploadView,
    ListingUploadProgressSSEView,
    OwnerCategoryListCreateView,
    OwnerListingCreateView,
    OwnerListingDetailView,
    OwnerListingListView,
)

urlpatterns = [
    path('owner/categories', OwnerCategoryListCreateView.as_view(), name='owner-categories'),
    path('owner', OwnerListingListView.as_view(), name='owner-listings'),
    path('owner/create', OwnerListingCreateView.as_view(), name='owner-create-listing'),
    path('owner/<str:listing_slug>', OwnerListingDetailView.as_view(), name='owner-listing-detail'),
    path('agent/bookings', AgentBookingListingListView.as_view(), name='agent-booking-listings'),
    path('uploads/image', ListingImageUploadView.as_view(), name='listing-image-upload'),
    path('uploads/progress/<str:upload_id>', ListingUploadProgressSSEView.as_view(), name='listing-upload-progress'),
]
