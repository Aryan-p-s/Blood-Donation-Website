from django.urls import path
from django.contrib.auth import views as auth_views
from django.contrib.auth.views import LogoutView
from . import views



urlpatterns = [
    path("profile/edit/details/", views.edit_profile_details, name="edit_profile_details"),
    path('my_accepted_requests/', views.my_accepted_requests, name='my_accepted_requests'),
    path('donor/dashboard/', views.donor_dashboard, name='donor_dashboard'),
    path('requester/dashboard/', views.requester_dashboard, name='requester_dashboard'),
    path('donate/<int:pk>/', views.donate_request, name='donate_request'),
    path('dashboard', views.dashboard, name='dashboard'),
    path('request/accept/<int:id>/', views.accept_request, name='accept_request'),
    path('contact/us/', views.contact_us, name='contact_us'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('about/', views.about, name='about'),
    path('hospital/', views.hospital, name='hospital'),
    path('blood/request/dashboard/', views.blood_request_dashboard, name='blood_request_dashboard'),
    path('search/blood/', views.search_blood, name='search_blood'),
    path('', views.home, name='home'),
    path('request/create/', views.request_create_page, name='request_create'),
    path('find/', views.find_page, name='find'),
    path('login/', auth_views.LoginView.as_view(template_name='website/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('signup/', views.signup, name='signup'),
    path('profile/', views.profile, name='profile'),
    path('blood-requests/', views.request_list, name='request_list'),
    path('accepted-requests/', views.accepted_requests, name='accepted_requests'),

]