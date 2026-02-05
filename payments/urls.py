from django.urls import path
from . import views

urlpatterns = [
    path('', views.accounts_dashboard, name='accounts_dashboard'),
    path('student/<str:regno>/', views.student_portal, name='student_portal'),
    path('history/<str:regno>/', views.payment_history, name='payment_history'),
    path('reports/', views.reports, name='reports'),
]