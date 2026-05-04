// dashboard.js
document.addEventListener('DOMContentLoaded', function() {
    loadSummary();
    loadSuspects();
    setupFilters();
});

let allSuspects = [];
let departmentChart = null;

function loadSummary() {
    fetch('/api/summary')
        .then(response => response.json())
        .then(data => {
            document.getElementById('total-suspects').textContent = data.total_suspects;
            document.getElementById('high-risk').textContent = data.high_risk;
            document.getElementById('medium-risk').textContent = data.medium_risk;
            document.getElementById('low-risk').textContent = data.low_risk;

            // Update department chart
            updateDepartmentChart(data.department_breakdown);
        })
        .catch(error => console.error('Error loading summary:', error));
}

function updateDepartmentChart(departmentData) {
    const ctx = document.getElementById('departmentChart').getContext('2d');

    if (departmentChart) {
        departmentChart.destroy();
    }

    const labels = Object.keys(departmentData);
    const values = Object.values(departmentData);

    departmentChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Suspected Ghost Workers',
                data: values,
                backgroundColor: 'rgba(255, 99, 132, 0.6)',
                borderColor: 'rgba(255, 99, 132, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

function loadSuspects() {
    fetch('/api/suspects')
        .then(response => response.json())
        .then(data => {
            allSuspects = data;
            displaySuspects(data);
            populateDepartmentFilter(data);
        })
        .catch(error => console.error('Error loading suspects:', error));
}

function displaySuspects(suspects) {
    const container = document.getElementById('suspects-list');
    container.innerHTML = '';

    suspects.forEach(suspect => {
        const riskClass = getRiskClass(suspect.risk_score);
        const card = document.createElement('div');
        card.className = `col-md-6 suspect-card`;
        card.innerHTML = `
            <div class="card ${riskClass}">
                <div class="card-body">
                    <h6 class="card-title">${suspect.name}</h6>
                    <p class="card-text">
                        <strong>ID:</strong> ${suspect.employee_id}<br>
                        <strong>Department:</strong> ${suspect.department}<br>
                        <strong>Detection:</strong> ${suspect.detection_type}<br>
                        <strong>Risk Score:</strong> ${(suspect.risk_score * 100).toFixed(1)}%<br>
                        <strong>Reason:</strong> ${suspect.reason}
                    </p>
                    <button class="btn btn-sm btn-primary" onclick="viewEmployeeDetails(${suspect.employee_id})">
                        View Details
                    </button>
                </div>
            </div>
        `;
        container.appendChild(card);
    });
}

function getRiskClass(score) {
    if (score >= 0.8) return 'high-risk';
    if (score >= 0.5) return 'medium-risk';
    return 'low-risk';
}

function populateDepartmentFilter(suspects) {
    const departmentFilter = document.getElementById('department-filter');
    const departments = [...new Set(suspects.map(s => s.department))].sort();

    departments.forEach(dept => {
        const option = document.createElement('option');
        option.value = dept;
        option.textContent = dept;
        departmentFilter.appendChild(option);
    });
}

function setupFilters() {
    const searchInput = document.getElementById('search-input');
    const departmentFilter = document.getElementById('department-filter');
    const statusFilter = document.getElementById('status-filter');

    function applyFilters() {
        const searchTerm = searchInput.value.toLowerCase();
        const selectedDepartment = departmentFilter.value;
        const selectedStatus = statusFilter.value;

        let filtered = allSuspects.filter(suspect => {
            const matchesSearch = suspect.name.toLowerCase().includes(searchTerm) ||
                                suspect.employee_id.toString().includes(searchTerm);
            const matchesDepartment = !selectedDepartment || suspect.department === selectedDepartment;
            const matchesStatus = !selectedStatus || suspect.status === selectedStatus;

            return matchesSearch && matchesDepartment && matchesStatus;
        });

        displaySuspects(filtered);
    }

    searchInput.addEventListener('input', applyFilters);
    departmentFilter.addEventListener('change', applyFilters);
    statusFilter.addEventListener('change', applyFilters);
}

function viewEmployeeDetails(employeeId) {
    fetch(`/api/employee/${employeeId}`)
        .then(response => response.json())
        .then(data => {
            const modal = new bootstrap.Modal(document.getElementById('employeeModal'));
            const detailsContainer = document.getElementById('employee-details');

            detailsContainer.innerHTML = `
                <div class="row">
                    <div class="col-md-6">
                        <h5>Basic Information</h5>
                        <p><strong>Name:</strong> ${data.name}</p>
                        <p><strong>National ID:</strong> ${data.national_id}</p>
                        <p><strong>Department:</strong> ${data.department}</p>
                        <p><strong>Position:</strong> ${data.position}</p>
                        <p><strong>Status:</strong> ${data.status}</p>
                        <p><strong>Hire Date:</strong> ${data.hire_date}</p>
                    </div>
                    <div class="col-md-6">
                        <h5>Recent Activity</h5>
                        <p><strong>Payroll Records:</strong> ${data.payroll.length}</p>
                        <p><strong>Attendance Records:</strong> ${data.attendance.length}</p>
                        <p><strong>Bank Accounts:</strong> ${data.bank_accounts.length}</p>
                    </div>
                </div>
                <div class="mt-3">
                    <h6>Bank Accounts</h6>
                    <ul>
                        ${data.bank_accounts.map(acc => `<li>${acc.bank_name}: ${acc.account_number}</li>`).join('')}
                    </ul>
                </div>
            `;

            modal.show();
        })
        .catch(error => console.error('Error loading employee details:', error));
}