const forecastBtn = document.getElementById('forecastBtn');
const csvUpload = document.getElementById('csvUpload');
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
        let response;
        const file = csvUpload.files[0];
        
        if (file) {
            // Upload new CSV
            const formData = new FormData();
            formData.append('csv_file', file);
            response = await fetch('/upload_forecast', {
                method: 'POST',
                body: formData
            });
            forecastBtn.textContent = '📁 New CSV Forecast...';
        } else {
            // Fallback to hardcoded
            response = await fetch('/forecast');
        }
        
        const data = await response.json();
        
        if (data.error) {
            throw new Error(data.error);
        }
        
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
        forecastBtn.textContent = '🔮 Generate Forecast';
        forecastBtn.classList.remove('loading');
        forecastBtn.disabled = false;
    }
});
