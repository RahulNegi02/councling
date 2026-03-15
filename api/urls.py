from django.urls import path
from . import views

urlpatterns = [
    # OTP
    path('auth/send-otp/', views.send_otp, name='send_otp'),
    path('auth/verify-otp/', views.verify_otp, name='verify_otp'),
    
    # OAuth
    path('auth/google/login/', views.google_auth, name='google_auth'),
    path('auth/google/callback/', views.google_callback, name='google_callback'),
    path('auth/github/login/', views.github_auth, name='github_auth'),
    path('auth/github/callback/', views.github_callback, name='github_callback'),
    
    # Authentication
    path('auth/firebase-login/', views.firebase_login, name='firebase_login'),
    path('auth/student/register/', views.student_register, name='student_register'),
    path('auth/admin/register/', views.admin_register, name='admin_register'),
    path('auth/login/', views.login_view, name='login'),
    
    # Student endpoints
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('student/marks/', views.submit_marks, name='submit_marks'),
    path('student/preferences/', views.submit_preferences, name='submit_preferences'),
    path('student/accept-seat/', views.accept_seat, name='accept_seat'),
    path('student/payment/', views.submit_payment, name='submit_payment'),
    
    # Admin endpoints
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/merit-list/', views.merit_list, name='merit_list'),
    path('admin/allocate-seat/', views.allocate_seat, name='allocate_seat'),
    path('admin/verify-payment/', views.verify_payment, name='verify_payment'),
    path('admin/generate-offer/', views.generate_offer_letter, name='generate_offer'),
    
    # Utility
    path('branches/', views.get_branches, name='get_branches'),
]