from rest_framework import viewsets, status, permissions, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q, Count
from .models import BloodRequest, Hospital, Feedback, Donation, Donor
from .serializers import (
    BloodRequestSerializer,
    HospitalSerializer,
    FeedbackSerializer,
    DonationSerializer,
    DonorSerializer,
)


class IsOwnerOrReadOnly(permissions.BasePermission):

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        user_id = getattr(obj, 'user_id', None)
        return request.user.is_authenticated and user_id == request.user.id


class BloodRequestViewSet(viewsets.ModelViewSet):

    queryset = BloodRequest.objects.select_related('user', 'accepted_by').all()
    serializer_class = BloodRequestSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user, status='Pending')

    def get_queryset(self):
        qs = super().get_queryset()
        request = self.request
        user = request.user

        mine = request.query_params.get('mine')
        if mine == 'true' and user.is_authenticated:
            qs = qs.filter(user=user)

        accepted = request.query_params.get('accepted')
        if accepted == 'true' and user.is_authenticated:
            qs = qs.filter(accepted_by=user)

        status_param = request.query_params.get('status')
        if status_param:
            qs = qs.filter(status__iexact=status_param)

        blood_group = request.query_params.get('blood_group')
        if blood_group:
            qs = qs.filter(blood_group=blood_group)

        city = request.query_params.get('city')
        if city:
            qs = qs.filter(city__icontains=city)

        return qs

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def accept(self, request, pk=None):

        br = self.get_object()
        if br.status == 'Accepted':
            return Response({'detail': 'This request is already accepted.'},
                            status=status.HTTP_400_BAD_REQUEST)

        br.status = 'Accepted'
        br.accepted_by = request.user
        br.save()

        Donation.objects.create(user=request.user, request=br)

        serializer = self.get_serializer(br)
        return Response(serializer.data, status=status.HTTP_200_OK)


class HospitalViewSet(viewsets.ModelViewSet):
    queryset = Hospital.objects.all()
    serializer_class = HospitalSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class FeedbackViewSet(mixins.CreateModelMixin,
                      mixins.ListModelMixin,
                      mixins.DestroyModelMixin,
                      viewsets.GenericViewSet):
    queryset = Feedback.objects.all().order_by('-created_at')
    serializer_class = FeedbackSerializer

    def get_permissions(self):
        if self.action in ['list', 'destroy']:
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny()]


class DonationViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):

    queryset = Donation.objects.select_related('user', 'request').all()
    serializer_class = DonationSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not user.is_staff:
            qs = qs.filter(user=user)
        return qs


class DonorViewSet(viewsets.ModelViewSet):
    queryset = Donor.objects.select_related('user').all()
    serializer_class = DonorSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
