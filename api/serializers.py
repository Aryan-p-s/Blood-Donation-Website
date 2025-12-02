from rest_framework import serializers
from .models import BloodRequest, Hospital, Feedback, Donation, Donor


class BloodRequestSerializer(serializers.ModelSerializer):
    requester_username = serializers.ReadOnlyField(source='user.username')
    accepted_by_username = serializers.ReadOnlyField(source='accepted_by.username')

    class Meta:
        model = BloodRequest
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'user', 'status', 'accepted_by')

    def create(self, validated_data):
        validated_data.setdefault('status', 'Pending')
        return super().create(validated_data)


class HospitalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hospital
        fields = '__all__'


class FeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feedback
        fields = '__all__'
        read_only_fields = ('id', 'created_at')


class DonationSerializer(serializers.ModelSerializer):
    request = BloodRequestSerializer(read_only=True)

    class Meta:
        model = Donation
        fields = '__all__'


class DonorSerializer(serializers.ModelSerializer):
    username = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = Donor
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'user', 'username')
