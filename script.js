const forecastBtn = document.getElementById('forecastBtn');
const chartCanvas = document.getElementById('forecastChart');
const rmseVal = document.getElementById('rmse-val');
const rmseEl = document.getElementById('rmse');
const mapeEl = document.getElementById('mape');

let chart;

forecastBtn.addEventListener('click', async () => {
    forecastBtn.textContent = '⏳ Forecasting...';
    forecastBtn.classList.add('loading');
    forecastBtn.disabled = true;
    
    try {
        const response = await fetch('/forecast');
        const data = await response.json();
        
        // Update metrics
        rmseVal.textContent = data.rmse.toFixed(0);
        rmseEl.textContent = data.rmse.toFixed(0);
        mapeEl.textContent = data.mape.toFixed(1) + '%';
        
        // Create chart
        const ctx = chartCanvas.getContext('2d');
        if (chart) chart.destroy();
        
        chart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.dates,
                datasets: [
                    {
                        label: 'Forecast',
                        data: data.forecast,
                        borderColor: '#e74c3c',
                        backgroundColor: 'rgba(231, 76, 60, 0.1)',
                        fill: true,
                        tension: 0.4,
                        borderWidth: 3
                    },
                    {
                        label: 'Confidence Lower',
                        data: data.lower,
                        borderColor: 'rgba(231, 76, 60, 0.3)',
                        borderWidth: 1,
                        fill: false,
                        pointRadius: 0
                    },
                    {
                        label: 'Confidence Upper',
                        data: data.upper,
                        borderColor: 'rgba(231, 76, 60, 0.3)',
                        borderWidth: 1,
                        fill: '-1',
                        pointRadius: 0,
                        backgroundColor: 'rgba(231, 76, 60, 0.05)'
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: { beginAtZero: true }
                },
                plugins: {
                    legend: { display: true }
                }
            }
        });
        
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        forecastBtn.textContent = '🔮 New Forecast';
        forecastBtn.classList.remove('loading');
        forecastBtn.disabled = false;
    }
});
