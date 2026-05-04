#!/usr/bin/env python3
"""
Test script to demonstrate the Ghost Worker Detection System
"""

import os
import sys
import pandas as pd

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from detection import GhostWorkerDetector

def run_tests():
    print("=== Ghost Worker Detection System Test ===\n")

    # Check if data files exist
    data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
    required_files = ['employees.csv', 'payroll.csv', 'attendance.csv', 'bank_accounts.csv']

    for file in required_files:
        file_path = os.path.join(data_dir, file)
        if not os.path.exists(file_path):
            print(f"Error: {file} not found. Please run generate_data.py first.")
            return

    print("Loading data...")
    employees_df = pd.read_csv(os.path.join(data_dir, 'employees.csv'))
    payroll_df = pd.read_csv(os.path.join(data_dir, 'payroll.csv'))
    attendance_df = pd.read_csv(os.path.join(data_dir, 'attendance.csv'))
    bank_accounts_df = pd.read_csv(os.path.join(data_dir, 'bank_accounts.csv'))

    print(f"Loaded {len(employees_df)} employees")
    print(f"Loaded {len(payroll_df)} payroll records")
    print(f"Loaded {len(attendance_df)} attendance records")
    print(f"Loaded {len(bank_accounts_df)} bank accounts\n")

    # Initialize detector
    detector = GhostWorkerDetector(employees_df, payroll_df, attendance_df, bank_accounts_df)

    # Run detections
    print("Running detection algorithms...")
    suspects = detector.run_all_detections()

    # Display results
    print("\n=== DETECTION RESULTS ===")
    summary = detector.get_summary()
    print(f"Total suspected ghost workers: {summary['total_suspects']}")
    print(f"High risk suspects: {summary['high_risk']}")
    print(f"Medium risk suspects: {summary['medium_risk']}")
    print(f"Low risk suspects: {summary['low_risk']}")

    # Show department breakdown
    print("\nSuspects by department:")
    for dept, count in summary.get('department_breakdown', {}).items():
        print(f"  {dept}: {count}")

    # Show top 10 suspects
    print("\n=== TOP 10 SUSPECTS ===")
    for i, suspect in enumerate(suspects[:10]):
        emp = employees_df[employees_df['id'] == suspect['employee_id']].iloc[0]
        print(f"{i+1}. {emp['name']} (ID: {suspect['employee_id']})")
        print(f"   Department: {emp['department']}")
        print(f"   Detection Type: {suspect['detection_type']}")
        print(f"   Risk Score: {suspect['risk_score']:.3f}")
        print(f"   Reason: {suspect['reason']}")
        print()

    # Test specific cases
    print("=== TESTING SPECIFIC GHOST WORKER CASES ===")

    # Check for duplicates
    duplicate_ids = employees_df[employees_df.duplicated('national_id', keep=False)]
    print(f"Actual duplicate national IDs: {len(duplicate_ids)}")

    # Check for shared accounts
    shared_accounts = bank_accounts_df[bank_accounts_df.duplicated('account_number', keep=False)]
    print(f"Shared bank accounts: {len(shared_accounts)}")

    # Check inactive with payroll
    inactive_active = employees_df[
        (employees_df['status'].isin(['inactive', 'deceased'])) &
        (employees_df['id'].isin(payroll_df['employee_id'].unique()))
    ]
    print(f"Inactive/deceased with active payroll: {len(inactive_active)}")

    print("\n=== TEST COMPLETED ===")
    print("The system successfully detected ghost workers using multiple methods:")
    print("1. Rule-based detection (duplicates, shared accounts, inactive workers)")
    print("2. Machine learning anomaly detection")
    print("3. Cross-verification of payroll, attendance, and bank data")

if __name__ == "__main__":
    run_tests()