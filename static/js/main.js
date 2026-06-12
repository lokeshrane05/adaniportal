document.addEventListener('DOMContentLoaded', () => {
    // 1. Mobile Menu Toggling
    const menuToggle = document.querySelector('.menu-toggle');
    const sidebar = document.querySelector('.sidebar');
    
    // Create overlay if it doesn't exist
    let overlay = document.querySelector('.sidebar-overlay');
    if (!overlay && sidebar) {
        overlay = document.createElement('div');
        overlay.className = 'sidebar-overlay';
        document.body.appendChild(overlay);
    }
    
    if (menuToggle && sidebar && overlay) {
        menuToggle.addEventListener('click', () => {
            sidebar.classList.toggle('open');
            overlay.classList.toggle('active');
        });
        
        overlay.addEventListener('click', () => {
            sidebar.classList.remove('open');
            overlay.classList.remove('active');
        });
    }

    // 2. Flash Messages Auto-dismiss
    const flashMessages = document.querySelectorAll('.flash-message');
    flashMessages.forEach(msg => {
        // Auto-dismiss after 5 seconds
        setTimeout(() => {
            msg.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
            msg.style.opacity = '0';
            msg.style.transform = 'translateY(-10px)';
            setTimeout(() => msg.remove(), 500);
        }, 5000);

        // Manual close
        const closeBtn = msg.querySelector('.flash-close');
        if (closeBtn) {
            closeBtn.addEventListener('click', () => {
                msg.remove();
            });
        }
    });

    // 3. Confirm Delete Actions
    const deleteForms = document.querySelectorAll('.confirm-delete');
    deleteForms.forEach(form => {
        form.addEventListener('submit', (e) => {
            const confirmed = confirm('Are you sure you want to delete this item? This action cannot be undone.');
            if (!confirmed) {
                e.preventDefault();
            }
        });
    });

    // 4. Modal/Forms Toggle Helpers (if any, like add/edit forms on rules and contacts)
    window.toggleElement = (id) => {
        const el = document.getElementById(id);
        if (el) {
            if (el.style.display === 'none' || el.style.display === '') {
                el.style.display = 'block';
                el.scrollIntoView({ behavior: 'smooth' });
            } else {
                el.style.display = 'none';
            }
        }
    };

    // 5. Chart.js Analytics (Admin Dashboard)
    initAnalyticsCharts();
});

function initAnalyticsCharts() {
    const attendanceCtx = document.getElementById('attendanceChart');
    const incidentsCtx = document.getElementById('incidentsChart');
    const quizCtx = document.getElementById('quizChart');

    if (attendanceCtx) {
        fetch('/api/analytics/attendance')
            .then(res => res.json())
            .then(data => {
                const labels = data.map(item => item.date);
                const presentData = data.map(item => item.present);
                const absentData = data.map(item => item.absent);
                const leaveData = data.map(item => item.leave);

                new Chart(attendanceCtx, {
                    type: 'line',
                    data: {
                        labels: labels,
                        datasets: [
                            {
                                label: 'Present',
                                data: presentData,
                                borderColor: '#10b981',
                                backgroundColor: 'rgba(16, 185, 129, 0.1)',
                                borderWidth: 2,
                                tension: 0.3,
                                fill: true
                            },
                            {
                                label: 'Absent',
                                data: absentData,
                                borderColor: '#ef4444',
                                backgroundColor: 'rgba(239, 68, 68, 0.1)',
                                borderWidth: 2,
                                tension: 0.3,
                                fill: true
                            },
                            {
                                label: 'On Leave',
                                data: leaveData,
                                borderColor: '#3b82f6',
                                backgroundColor: 'rgba(59, 130, 246, 0.1)',
                                borderWidth: 2,
                                tension: 0.3,
                                fill: true
                            }
                        ]
                    },
                    options: {
                        responsive: true,
                        plugins: {
                            legend: {
                                labels: { color: '#94a3b8', font: { family: 'Outfit' } }
                            }
                        },
                        scales: {
                            x: {
                                grid: { color: 'rgba(255, 255, 255, 0.05)' },
                                ticks: { color: '#94a3b8' }
                            },
                            y: {
                                grid: { color: 'rgba(255, 255, 255, 0.05)' },
                                ticks: { color: '#94a3b8', stepSize: 1 }
                            }
                        }
                    }
                });
            })
            .catch(err => console.error('Error fetching attendance analytics:', err));
    }

    if (incidentsCtx) {
        fetch('/api/analytics/incidents')
            .then(res => res.json())
            .then(data => {
                // Render status breakdown (Doughnut)
                new Chart(incidentsCtx, {
                    type: 'doughnut',
                    data: {
                        labels: Object.keys(data.status),
                        datasets: [{
                            data: Object.values(data.status),
                            backgroundColor: ['#f59e0b', '#3b82f6', '#10b981'],
                            borderColor: '#121824',
                            borderWidth: 2
                        }]
                    },
                    options: {
                        responsive: true,
                        plugins: {
                            legend: {
                                position: 'bottom',
                                labels: { color: '#94a3b8', font: { family: 'Outfit' } }
                            }
                        }
                    }
                });
            })
            .catch(err => console.error('Error fetching incident analytics:', err));
    }

    if (quizCtx) {
        fetch('/api/analytics/quizzes')
            .then(res => res.json())
            .then(data => {
                new Chart(quizCtx, {
                    type: 'bar',
                    data: {
                        labels: Object.keys(data),
                        datasets: [{
                            label: 'Employees Count',
                            data: Object.values(data),
                            backgroundColor: ['#ef4444', '#f59e0b', '#10b981'],
                            borderColor: 'transparent',
                            borderRadius: 6
                        }]
                    },
                    options: {
                        responsive: true,
                        plugins: {
                            legend: { display: false }
                        },
                        scales: {
                            x: {
                                grid: { display: false },
                                ticks: { color: '#94a3b8' }
                            },
                            y: {
                                grid: { color: 'rgba(255, 255, 255, 0.05)' },
                                ticks: { color: '#94a3b8', stepSize: 1 }
                            }
                        }
                    }
                });
            })
            .catch(err => console.error('Error fetching quiz analytics:', err));
    }
}
