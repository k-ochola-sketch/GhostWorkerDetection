from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import pandas as pd
from detection import GhostWorkerDetector
import os

app = Flask(__name__)
CORS(app)

# Load data (in production, this would come from database)
def load_data():
    data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
    employees_df = pd.read_csv(os.path.join(data_dir, 'employees.csv'))
    payroll_df = pd.read_csv(os.path.join(data_dir, 'payroll.csv'))
    attendance_df = pd.read_csv(os.path.join(data_dir, 'attendance.csv'))
    bank_accounts_df = pd.read_csv(os.path.join(data_dir, 'bank_accounts.csv'))
    return employees_df, payroll_df, attendance_df, bank_accounts_df

@app.route('/')
def index():
    return render_template('dashboard.html')

@app.route('/api/suspects')
def get_suspects():
    employees_df, payroll_df, attendance_df, bank_accounts_df = load_data()

    detector = GhostWorkerDetector(employees_df, payroll_df, attendance_df, bank_accounts_df)
    suspects = detector.run_all_detections()

    # Add employee details to suspects
    for suspect in suspects:
        emp = employees_df[employees_df['id'] == suspect['employee_id']].iloc[0]
        suspect['name'] = emp['name']
        suspect['department'] = emp['department']
        suspect['status'] = emp['status']

    return jsonify(suspects)

@app.route('/api/summary')
def get_summary():
    employees_df, payroll_df, attendance_df, bank_accounts_df = load_data()

    detector = GhostWorkerDetector(employees_df, payroll_df, attendance_df, bank_accounts_df)
    suspects = detector.run_all_detections()
    summary = detector.get_summary()

    # Department breakdown
    department_counts = {}
    for suspect in suspects:
        dept = suspect.get('department', 'Unknown')
        department_counts[dept] = department_counts.get(dept, 0) + 1

    summary['department_breakdown'] = department_counts
    return jsonify(summary)

@app.route('/api/employee/<int:employee_id>')
def get_employee_details(employee_id):
    employees_df, payroll_df, attendance_df, bank_accounts_df = load_data()

    emp = employees_df[employees_df['id'] == employee_id]
    if emp.empty:
        return jsonify({'error': 'Employee not found'}), 404

    emp_data = emp.iloc[0].to_dict()

    # Add related data
    emp_payroll = payroll_df[payroll_df['employee_id'] == employee_id].to_dict('records')
    emp_attendance = attendance_df[attendance_df['employee_id'] == employee_id].to_dict('records')
    emp_bank = bank_accounts_df[bank_accounts_df['employee_id'] == employee_id].to_dict('records')

    emp_data['payroll'] = emp_payroll
    emp_data['attendance'] = emp_attendance
    emp_data['bank_accounts'] = emp_bank

    return jsonify(emp_data)

@app.route('/api/search')
def search_employees():
    query = request.args.get('q', '').lower()
    department = request.args.get('department', '')
    status = request.args.get('status', '')

    employees_df, _, _, _ = load_data()

    results = employees_df.copy()

    if query:
        results = results[
            results['name'].str.lower().str.contains(query) |
            results['national_id'].str.contains(query)
        ]

    if department:
        results = results[results['department'] == department]

    if status:
        results = results[results['status'] == status]

    return jsonify(results.head(50).to_dict('records'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)