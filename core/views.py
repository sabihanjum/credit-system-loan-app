from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Customer, Loan
from .serializers import CustomerSerializer, LoanSerializer
from django.shortcuts import get_object_or_404
from django.db.models import Sum
import math

class RegisterCustomerView(APIView):
    def post(self, request):
        data = request.data
        approved_limit = round(36 * int(data['monthly_income']) / 100000) * 100000
        customer = Customer.objects.create(
            first_name=data['first_name'],
            last_name=data['last_name'],
            age=data['age'],
            phone_number=data['phone_number'],
            monthly_salary=data['monthly_income'],
            approved_limit=approved_limit
        )
        serializer = CustomerSerializer(customer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class CheckEligibilityView(APIView):
    def post(self, request):
        customer_id = request.data.get('customer_id')
        loan_amount = float(request.data.get('loan_amount'))
        interest_rate = float(request.data.get('interest_rate'))
        tenure = int(request.data.get('tenure'))
        
        customer = get_object_or_404(Customer, id=customer_id)
        loans = Loan.objects.filter(customer=customer)
        
        # Calculate credit score (example logic based on description)
        score = 50
        total_loan_amount = loans.aggregate(Sum('loan_amount'))['loan_amount__sum'] or 0
        paid_on_time = sum([l.emis_paid_on_time for l in loans])
        total_emis = sum([l.tenure for l in loans])
        paid_ratio = paid_on_time / total_emis if total_emis > 0 else 1
        score += int(paid_ratio * 50)
        
        if total_loan_amount > customer.approved_limit or (loan_amount + customer.current_debt) > customer.approved_limit:
            score = 0

        # Score to approval logic
        approval, corrected_interest_rate = False, interest_rate
        if score > 50:
            approval = True
        elif 30 < score <= 50:
            approval = interest_rate >= 12
            if not approval:
                corrected_interest_rate = 12.0
        elif 10 < score <= 30:
            approval = interest_rate >= 16
            if not approval:
                corrected_interest_rate = 16.0
        
        # EMI calculation (using compound interest formula)
        r = corrected_interest_rate / (12 * 100)
        emi = (loan_amount * r * (1 + r) ** tenure) / ((1 + r) ** tenure - 1) if r > 0 else loan_amount / tenure
        
        if (emi * tenure > customer.monthly_salary * 0.5):
            approval = False

        return Response({
            "customer_id": customer.id,
            "approval": approval,
            "interest_rate": interest_rate,
            "corrected_interest_rate": corrected_interest_rate,
            "tenure": tenure,
            "monthly_installment": round(emi, 2)
        }, status=status.HTTP_200_OK)

class CreateLoanView(APIView):
    def post(self, request):
        eligibility_view = CheckEligibilityView()
        resp = eligibility_view.post(request)
        data = resp.data
        if not data['approval']:
            return Response({
                "loan_id": None,
                "customer_id": request.data.get('customer_id'),
                "loan_approved": False,
                "message": "Loan not approved",
                "monthly_installment": data['monthly_installment']
            }, status=status.HTTP_400_BAD_REQUEST)
            
        customer = get_object_or_404(Customer, id=request.data.get('customer_id'))
        loan = Loan.objects.create(
            customer=customer,
            loan_amount=request.data.get('loan_amount'),
            tenure=request.data.get('tenure'),
            interest_rate=data['corrected_interest_rate'],
            monthly_repayment=data['monthly_installment'],
            emis_paid_on_time=0,  # Set default to 0 for new loan
            start_date=request.data.get('start_date', None),
            end_date=request.data.get('end_date', None)
        )
        serializer = LoanSerializer(loan)
        return Response({
            "loan_id": loan.id,
            "customer_id": customer.id,
            "loan_approved": True,
            "message": "Loan approved",
            "monthly_installment": loan.monthly_repayment
        }, status=status.HTTP_201_CREATED)

class ViewLoanView(APIView):
    def get(self, request, loan_id):
        loan = get_object_or_404(Loan, id=loan_id)
        customer = loan.customer
        return Response({
            "loan_id": loan.id,
            "customer": {
                "id": customer.id,
                "first_name": customer.first_name,
                "last_name": customer.last_name,
                "phone_number": customer.phone_number,
                "age": customer.age,
            },
            "loan_amount": loan.loan_amount,
            "interest_rate": loan.interest_rate,
            "loan_approved": True,
            "monthly_installment": loan.monthly_repayment,
            "tenure": loan.tenure
        })

class ViewCustomerLoansView(APIView):
    def get(self, request, customer_id):
        loans = Loan.objects.filter(customer__id=customer_id)
        response = []
        for loan in loans:
            repayments_left = loan.tenure - loan.emis_paid_on_time
            response.append({
                "loan_id": loan.id,
                "loan_amount": loan.loan_amount,
                "loan_approved": True,
                "interest_rate": loan.interest_rate,
                "monthly_installment": loan.monthly_repayment,
                "repayments_left": repayments_left
            })
        return Response(response)
