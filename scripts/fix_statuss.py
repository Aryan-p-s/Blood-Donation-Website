import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE','blood_donation.settings')
import django
django.setup()
from api.models import BloodRequest
qs = BloodRequest.objects.filter(status__isnull=True) | BloodRequest.objects.filter(status='')
for r in qs:
    r.status = 'Pending'
    r.save()
print('Patched', qs.count(), 'rows')
