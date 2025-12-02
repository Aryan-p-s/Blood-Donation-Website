from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    BloodRequestViewSet,
    HospitalViewSet,
    FeedbackViewSet,
    DonationViewSet,
    DonorViewSet,
)

router = DefaultRouter()
router.register(r'requests', BloodRequestViewSet, basename='bloodrequest')
router.register(r'hospitals', HospitalViewSet, basename='hospital')
router.register(r'feedback', FeedbackViewSet, basename='feedback')
router.register(r'donations', DonationViewSet, basename='donation')
router.register(r'donors', DonorViewSet, basename='donor')

urlpatterns = [
    path('', include(router.urls)),
]
