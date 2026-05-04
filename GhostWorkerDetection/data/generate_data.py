import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import string

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# Number of employees
NUM_EMPLOYEES = 1000

# Departments
departments = ['Ministry of Health', 'Ministry of Education', 'Ministry of Finance',
               'Ministry of Transport', 'Ministry of Agriculture', 'Ministry of Interior']

# Positions
positions = ['Clerk', 'Officer', 'Assistant Director', 'Director', 'Secretary', 'Driver']

# Banks
banks = ['Kenya Commercial Bank', 'Equity Bank', 'Cooperative Bank', 'Absa Bank', 'Standard Chartered']

def generate_national_id():
    """Generate a realistic Kenyan National ID"""
    return ''.join(random.choices(string.digits, k=8))

def generate_name():
    """Generate random names"""
    first_names = ['John', 'Mary', 'David', 'Sarah', 'Michael', 'Anna', 'Peter', 'Grace', 'James', 'Elizabeth']
    last_names = ['Kiprop', 'Wanjiku', 'Oduya', 'Njeri', 'Kilonzo', 'Achieng', 'Muthoni', 'Kamau', 'Wairimu', 'Ochieng']
    return f"{random.choice(first_names)} {random.choice(last_names)}"

def generate_date_of_birth():
    """Generate date of birth between 25-65 years old"""
    start_date = datetime.now() - timedelta(days=65*365)
    end_date = datetime.now() - timedelta(days=25*365)
    return start_date + (end_date - start_date) * random.random()

def generate_employees():
    """Generate employee data with intentional ghost workers"""
    employees = []

    for i in range(NUM_EMPLOYEES):
        emp = {
            'id': i + 1,
            'national_id': generate_national_id(),
            'name': generate_name(),
            'date_of_birth': generate_date_of_birth().date(),
            'department': random.choice(departments),
            'position': random.choice(positions),
            'hire_date': datetime.now() - timedelta(days=random.randint(30, 365*10)),
            'status': 'active'
        }
        employees.append(emp)

    # Create ghost workers
    # 1. Duplicates (50 cases)
    for i in range(50):
        original = random.choice(employees[:950])  # Choose from first 950
        duplicate = original.copy()
        duplicate['id'] = len(employees) + 1
        duplicate['name'] = original['name']  # Same name
        duplicate['national_id'] = original['national_id']  # Same ID
        employees.append(duplicate)

    # 2. Inactive workers (30 cases)
    for i in range(30):
        emp = random.choice(employees[:970])
        emp['status'] = 'inactive'  # But will still have payroll

    # 3. Deceased workers (20 cases)
    for i in range(20):
        emp = random.choice(employees[:980])
        emp['status'] = 'deceased'

    return pd.DataFrame(employees)

def generate_payroll(employees_df):
    """Generate payroll data"""
    payroll = []
    for _, emp in employees_df.iterrows():
        # Generate 12 months of payroll
        for month in range(12):
            payment_date = datetime.now() - timedelta(days=30 * month)
            salary = random.randint(30000, 150000)  # KES 30k-150k

            payroll.append({
                'employee_id': emp['id'],
                'salary': salary,
                'payment_date': payment_date.date(),
                'payment_method': 'bank'
            })
    return pd.DataFrame(payroll)

def generate_attendance(employees_df):
    """Generate attendance data"""
    attendance = []
    for _, emp in employees_df.iterrows():
        # Generate attendance for last 30 days
        for day in range(30):
            date = datetime.now() - timedelta(days=day)

            # Skip weekends
            if date.weekday() >= 5:
                continue

            # For inactive/deceased employees, sometimes no attendance
            if emp['status'] in ['inactive', 'deceased'] and random.random() < 0.7:
                continue

            check_in = datetime.combine(date, datetime.min.time()) + timedelta(hours=8, minutes=random.randint(0, 30))
            check_out = check_in + timedelta(hours=8)

            attendance.append({
                'employee_id': emp['id'],
                'check_in': check_in,
                'check_out': check_out,
                'date': date.date(),
                'status': 'present'
            })
    return pd.DataFrame(attendance)

def generate_bank_accounts(employees_df):
    """Generate bank account data with shared accounts"""
    bank_accounts = []
    used_accounts = set()

    for _, emp in employees_df.iterrows():
        # Some employees share accounts (ghost workers)
        if random.random() < 0.02:  # 2% share accounts
            if used_accounts:
                account_number = random.choice(list(used_accounts))
            else:
                account_number = ''.join(random.choices(string.digits, k=10))
        else:
            account_number = ''.join(random.choices(string.digits, k=10))

        used_accounts.add(account_number)

        bank_accounts.append({
            'employee_id': emp['id'],
            'account_number': account_number,
            'bank_name': random.choice(banks),
            'account_type': random.choice(['savings', 'checking'])
        })

    return pd.DataFrame(bank_accounts)

if __name__ == "__main__":
    print("Generating sample data...")

    # Generate data
    employees_df = generate_employees()
    payroll_df = generate_payroll(employees_df)
    attendance_df = generate_attendance(employees_df)
    bank_accounts_df = generate_bank_accounts(employees_df)

    # Save to CSV files
    employees_df.to_csv('data/employees.csv', index=False)
    payroll_df.to_csv('data/payroll.csv', index=False)
    attendance_df.to_csv('data/attendance.csv', index=False)
    bank_accounts_df.to_csv('data/bank_accounts.csv', index=False)

    print(f"Generated {len(employees_df)} employees")
    print(f"Generated {len(payroll_df)} payroll records")
    print(f"Generated {len(attendance_df)} attendance records")
    print(f"Generated {len(bank_accounts_df)} bank accounts")

    print("Data generation complete!")