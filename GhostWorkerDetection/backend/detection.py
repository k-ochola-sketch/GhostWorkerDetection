import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import numpy as np
from collections import defaultdict

class GhostWorkerDetector:
    def __init__(self, employees_df, payroll_df, attendance_df, bank_accounts_df):
        self.employees = employees_df
        self.payroll = payroll_df
        self.attendance = attendance_df
        self.bank_accounts = bank_accounts_df
        self.suspects = []

    def detect_duplicates(self):
        """Detect duplicate employees based on national_id, name, and bank account"""
        print("Detecting duplicate identities...")

        # Group by national_id
        id_groups = self.employees.groupby('national_id')
        for national_id, group in id_groups:
            if len(group) > 1:
                for idx, emp in group.iterrows():
                    self.suspects.append({
                        'employee_id': emp['id'],
                        'detection_type': 'duplicate_national_id',
                        'risk_score': 0.9,
                        'reason': f"Multiple employees with same national ID: {national_id}"
                    })

        # Group by name and bank account
        name_bank_groups = defaultdict(list)
        for _, emp in self.employees.iterrows():
            bank_acc = self.bank_accounts[self.bank_accounts['employee_id'] == emp['id']]
            if not bank_acc.empty:
                key = (emp['name'], bank_acc.iloc[0]['account_number'])
                name_bank_groups[key].append(emp['id'])

        for (name, account), emp_ids in name_bank_groups.items():
            if len(emp_ids) > 1:
                for emp_id in emp_ids:
                    self.suspects.append({
                        'employee_id': emp_id,
                        'detection_type': 'duplicate_name_bank',
                        'risk_score': 0.8,
                        'reason': f"Multiple employees with same name and bank account: {name}, {account}"
                    })

    def detect_inactive_workers(self):
        """Detect employees with no attendance but active payroll"""
        print("Detecting inactive workers...")

        # Get recent payroll (last 30 days)
        recent_payroll = self.payroll[
            pd.to_datetime(self.payroll['payment_date']) >= pd.Timestamp.now() - pd.DateOffset(days=30)
        ]

        # Get recent attendance (last 30 days)
        recent_attendance = self.attendance[
            pd.to_datetime(self.attendance['date']) >= pd.Timestamp.now() - pd.DateOffset(days=30)
        ]

        active_payroll_ids = set(recent_payroll['employee_id'].unique())
        attending_ids = set(recent_attendance['employee_id'].unique())

        inactive_with_payroll = active_payroll_ids - attending_ids

        for emp_id in inactive_with_payroll:
            emp = self.employees[self.employees['id'] == emp_id]
            if not emp.empty and emp.iloc[0]['status'] == 'active':
                self.suspects.append({
                    'employee_id': emp_id,
                    'detection_type': 'inactive_with_payroll',
                    'risk_score': 0.7,
                    'reason': "Active payroll but no recent attendance"
                })

    def detect_shared_accounts(self):
        """Detect multiple employees using the same bank account"""
        print("Detecting shared bank accounts...")

        account_groups = self.bank_accounts.groupby('account_number')
        for account_number, group in account_groups:
            if len(group) > 1:
                for _, row in group.iterrows():
                    self.suspects.append({
                        'employee_id': row['employee_id'],
                        'detection_type': 'shared_bank_account',
                        'risk_score': 0.95,
                        'reason': f"Bank account {account_number} shared by multiple employees"
                    })

    def detect_anomalies_ml(self):
        """Use machine learning to detect anomalous patterns"""
        print("Running ML anomaly detection...")

        # Prepare features for each employee
        features = []
        for _, emp in self.employees.iterrows():
            emp_payroll = self.payroll[self.payroll['employee_id'] == emp['id']]
            emp_attendance = self.attendance[self.attendance['employee_id'] == emp['id']]

            avg_salary = emp_payroll['salary'].mean() if not emp_payroll.empty else 0
            attendance_rate = len(emp_attendance) / 30  # Assuming 30 working days

            features.append({
                'employee_id': emp['id'],
                'avg_salary': avg_salary,
                'attendance_rate': attendance_rate,
                'department': emp['department']
            })

        features_df = pd.DataFrame(features)

        # One-hot encode department
        features_encoded = pd.get_dummies(features_df, columns=['department'])

        # Remove employee_id for training
        X = features_encoded.drop('employee_id', axis=1)

        # Scale features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        # Train Isolation Forest
        clf = IsolationForest(contamination=0.1, random_state=42)
        clf.fit(X_scaled)

        # Predict anomalies
        predictions = clf.predict(X_scaled)
        scores = clf.decision_function(X_scaled)

        # Anomalies are marked as -1
        anomaly_indices = np.where(predictions == -1)[0]

        for idx in anomaly_indices:
            emp_id = features_df.iloc[idx]['employee_id']
            score = scores[idx]
            risk_score = (score + 1) / 2  # Convert to 0-1 scale

            self.suspects.append({
                'employee_id': emp_id,
                'detection_type': 'ml_anomaly',
                'risk_score': risk_score,
                'reason': "Detected as anomaly by machine learning model"
            })

    def run_all_detections(self):
        """Run all detection methods"""
        self.detect_duplicates()
        self.detect_inactive_workers()
        self.detect_shared_accounts()
        self.detect_anomalies_ml()

        # Remove duplicates and sort by risk score
        unique_suspects = {}
        for suspect in self.suspects:
            emp_id = suspect['employee_id']
            if emp_id not in unique_suspects or suspect['risk_score'] > unique_suspects[emp_id]['risk_score']:
                unique_suspects[emp_id] = suspect

        self.suspects = list(unique_suspects.values())
        self.suspects.sort(key=lambda x: x['risk_score'], reverse=True)

        return self.suspects

    def get_summary(self):
        """Get summary of detection results"""
        total_suspects = len(self.suspects)
        high_risk = len([s for s in self.suspects if s['risk_score'] >= 0.8])
        medium_risk = len([s for s in self.suspects if 0.5 <= s['risk_score'] < 0.8])

        return {
            'total_suspects': total_suspects,
            'high_risk': high_risk,
            'medium_risk': medium_risk,
            'low_risk': total_suspects - high_risk - medium_risk
        }

if __name__ == "__main__":
    # Load data
    employees_df = pd.read_csv('data/employees.csv')
    payroll_df = pd.read_csv('data/payroll.csv')
    attendance_df = pd.read_csv('data/attendance.csv')
    bank_accounts_df = pd.read_csv('data/bank_accounts.csv')

    # Initialize detector
    detector = GhostWorkerDetector(employees_df, payroll_df, attendance_df, bank_accounts_df)

    # Run detections
    suspects = detector.run_all_detections()

    # Print results
    print(f"\nDetection Results:")
    print(f"Total suspected ghost workers: {len(suspects)}")

    summary = detector.get_summary()
    print(f"High risk: {summary['high_risk']}")
    print(f"Medium risk: {summary['medium_risk']}")
    print(f"Low risk: {summary['low_risk']}")

    # Show top 10 suspects
    print("\nTop 10 Suspects:")
    for i, suspect in enumerate(suspects[:10]):
        print(f"{i+1}. Employee ID {suspect['employee_id']}: {suspect['detection_type']} (Risk: {suspect['risk_score']:.2f})")
        print(f"   Reason: {suspect['reason']}")