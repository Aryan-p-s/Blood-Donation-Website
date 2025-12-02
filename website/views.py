from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import UserCreationForm
from django.http import JsonResponse, HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from api.models import BloodRequest, Donation, Donor, Hospital
from django.db.models import Q



def home(request):
    return render(request, "website/home.html")


def about(request):
    return render(request, "website/about.html")


def contact_us(request):
    return render(request, "website/contact_us.html")


def hospital(request):
    query = request.GET.get("q", "")

    if query:
        hospitals = Hospital.objects.filter(
            Q(name__icontains=query) | Q(city__icontains=query)
        )
    else:
        hospitals = Hospital.objects.all()

    return render(request, "website/hospital.html", {
        "hospitals": hospitals,
        "query": query
    })

@login_required
def dashboard(request):
    return render(request, "website/dashboard.html")


@login_required
def donor_dashboard(request):
    pending = BloodRequest.objects.filter(status="Pending").exclude(user=request.user)
    donations = Donation.objects.filter(user=request.user).select_related("request").order_by("-donated_at")
    return render(
        request,
        "website/donor_dashboard.html",
        {"pending": pending, "donations": donations},
    )


@login_required
def requester_dashboard(request):
    mine = BloodRequest.objects.filter(user=request.user).select_related("accepted_by", "accepted_by__donor_profile").order_by("-created_at")
    return render(request, "website/requester_dashboard.html", { "mine": mine })


@login_required
def request_create_page(request):
    if request.method == "POST":
        patient_name = request.POST.get("patient_name", "").strip()
        hospital_name = request.POST.get("hospital", "").strip()
        city = request.POST.get("city", "").strip()
        blood_group = request.POST.get("blood_group", "").strip()
        units = request.POST.get("units_needed") or request.POST.get("units") or 1
        contact_phone = request.POST.get("contact_phone", "").strip()
        message = request.POST.get("message", "").strip()

        if not (patient_name and hospital_name and city and blood_group and contact_phone):
            messages.error(request, "Please fill all required fields.")
        else:
            try:
                units_int = int(units)
            except (TypeError, ValueError):
                units_int = 1

            BloodRequest.objects.create(
                user=request.user,
                patient_name=patient_name,
                hospital=hospital_name,
                city=city,
                blood_group=blood_group,
                units_needed=units_int,
                contact_phone=contact_phone,
                message=message,
                status="Pending",
            )
            messages.success(request, "Blood request created successfully.")
            return redirect("request_list")

    return render(request, "website/request_create.html")


@login_required
def request_list(request):
    qs = BloodRequest.objects.filter(status="Pending")
    if request.user.is_authenticated:
        qs = qs.exclude(user=request.user)
    return render(request, "website/request_list.html", {"requests": qs})


@login_required
def donate_request(request, pk):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    br = get_object_or_404(BloodRequest, pk=pk)

    if br.status == "Accepted":
        return JsonResponse({"status": "already_accepted"}, status=400)

    br.status = "Accepted"
    br.accepted_by = request.user
    br.save()

    Donation.objects.create(user=request.user, request=br)

    return JsonResponse({"status": "ok"})


@login_required
def accepted_requests(request):
    donations = Donation.objects.filter(user=request.user).select_related("request").order_by("-donated_at")
    requests = [d.request for d in donations]
    return render(request, "website/accepted_requests.html", {"requests": requests})


def search_blood(request):
    return render(request, "website/search_blood.html")


@login_required
def blood_request_dashboard(request):
    return render(request, "website/blood_request_dashboard.html")


def find_page(request):
    return render(request, "website/find.html")


def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created and logged in.")
            return redirect("dashboard")
    else:
        form = UserCreationForm()
    return render(request, "website/signup.html", {"form": form})


@login_required
def profile(request):
    donor, created = Donor.objects.get_or_create(
        user=request.user,
        defaults={
            "name": request.user.username,
            "phone": "",
            "city": "",
            "blood_group": "",
        }
    )

    return render(request, "website/profile.html", {"donor": donor})


@user_passes_test(lambda u: u.is_staff)
def admin_dashboard(request):
    donors = Donor.objects.select_related("user").all()
    requests_qs = BloodRequest.objects.select_related("user", "accepted_by").all()
    donations = Donation.objects.select_related("user", "request").all()
    context = {
        "donors": donors,
        "requests": requests_qs,
        "donations": donations,
    }
    return render(request, "website/admin_dashboard.html", context)


@login_required
def accept_request(request, id):
    return donate_request(request, pk=id)

@login_required
def my_accepted_requests(request):
    requests = (
        BloodRequest.objects
        .filter(user=request.user, status="Accepted")
        .select_related("accepted_by")
        .order_by("-created_at")
    )

    return render(request, "website/accepted_by_list.html", {"requests": requests})

@login_required
def edit_profile_details(request):

    donor, created = Donor.objects.get_or_create(user=request.user)

    if request.method == "POST":
        donor.blood_group = request.POST.get("blood_group")
        donor.phone = request.POST.get("phone")
        donor.city = request.POST.get("city")
        donor.save()
        messages.success(request, "Profile updated successfully.")
        return redirect("profile")

    blood_groups = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
    return render(request, "website/edit_profile_details.html", {
        "donor": donor,
        "blood_groups": blood_groups
    })


