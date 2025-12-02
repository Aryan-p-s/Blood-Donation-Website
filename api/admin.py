from django.contrib import admin
from .models import BloodRequest, Donation, Feedback

admin.site.register(BloodRequest)
admin.site.register(Donation)
admin.site.register(Feedback)
