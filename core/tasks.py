import pandas as pd
from .models import Customer, Loan
from celery import shared_task

@shared_task
def ingest_customers(file_path):
    df = pd.read_excel(file_path)
    for _, row in df.iterrows():
        Customer.objects.update_or_create(
            id=row['customer_id'],
            defaults={
                'first_name': row['first_name'],
                'last_name': row['last_name'],
                'age': row['age'],
                'phone_number': row['phone_number'],
                'monthly_salary': row['monthly_salary'],
                'approved_limit': row['approved_limit'],
                'current_debt': row.get('current_debt', 0),
            }
        )

@shared_task
def ingest_loans(file_path):
    df = pd.read_excel(file_path)
    for _, row in df.iterrows():
        customer = Customer.objects.get(id=row['customer_id'])
        Loan.objects.update_or_create(
            id=row['loan_id'],
            defaults={
                'customer': customer,
                'loan_amount': row['loan_amount'],
                'tenure': row['tenure'],
                'interest_rate': row['interest_rate'],
                'monthly_repayment': row['monthly_repayment'],
                'emis_paid_on_time': row['EMIs_paid_on_time'],
                'start_date': row['start_date'],
                'end_date': row['end_date'],
            }
        )
