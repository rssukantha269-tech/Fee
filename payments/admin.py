from django.contrib import admin
from .models import Student, Fee

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('regno', 'name')
    search_fields = ('regno', 'name')

@admin.register(Fee)
class FeeAdmin(admin.ModelAdmin):
    list_display = ('student', 'amount_due', 'status', 'paid_on', 'verified_on')
    list_filter = ('status', 'paid_on')
    search_fields = ('student__regno', 'student__name')