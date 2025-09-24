from django.urls import path
from . import views  # Import views from your core app

urlpatterns = [
    path('register/', views.RegisterCustomerView.as_view()),
    path('check-eligibility/', views.CheckEligibilityView.as_view()),
    path('create-loan/', views.CreateLoanView.as_view()),
    path('view-loan/<int:loan_id>/', views.ViewLoanView.as_view()),
    path('view-loans/<int:customer_id>/', views.ViewCustomerLoansView.as_view()),
]
