from django.contrib import admin
from .models import *

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'gender', 'created_at']
    list_filter = ['gender', 'created_at']
    search_fields = ['user__username', 'user__email', 'phone']

@admin.register(AdminProfile)
class AdminProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'department', 'created_at']
    list_filter = ['department', 'created_at']

@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'total_seats', 'available_seats']
    list_filter = ['code']

@admin.register(AcademicMarks)
class AcademicMarksAdmin(admin.ModelAdmin):
    list_display = ['student', 'stream', 'hs_total', 'twelfth_total']
    list_filter = ['stream']

@admin.register(SeatAllocation)
class SeatAllocationAdmin(admin.ModelAdmin):
    list_display = ['student', 'preferred_branch1', 'preferred_branch2', 'allocated_branch', 'status']
    list_filter = ['status', 'allocated_branch']

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['student', 'amount', 'transaction_id', 'status', 'uploaded_at']
    list_filter = ['status', 'uploaded_at']

@admin.register(OfferLetter)
class OfferLetterAdmin(admin.ModelAdmin):
    list_display = ['student', 'generated_at']
    list_filter = ['generated_at']