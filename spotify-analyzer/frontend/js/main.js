// ========================================
// Spotify Playlist Analyzer - Main JavaScript
// ========================================

// Global variables
let currentFile = null;
let analysisData = null;
let charts = {};
let sparkUiUrl = 'http://localhost:4040';
let sparkUiAvailable = false;

// ========================================
// Utility Functions
// ========================================

function scrollToSection(sectionId) {
    document.getElementById(sectionId).scrollIntoView({ behavior: 'smooth' });
}

function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

// ========================================
// Auto-Load Default Dataset
// ========================================

async function loadDefaultDataset() {
    // DISABLED - Dashboard should only show after user uploads a file
    console.log('ℹ️ Auto-load disabled. Please upload a dataset to begin.');
}

// ========================================
// File Upload Handlers
// ========================================

document.addEventListener('DOMContentLoaded', function() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');

    // Auto-load default dataset on page load
    loadDefaultDataset();

    // Drag and drop handlers
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = 'var(--primary-color)';
        uploadArea.style.background = 'rgba(29, 185, 84, 0.1)';
    });

    uploadArea.addEventListener('dragleave', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = 'var(--gray-300)';
        uploadArea.style.background = 'transparent';
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = 'var(--gray-300)';
        uploadArea.style.background = 'transparent';
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileSelect(files[0]);
        }
    });

    // File input change handler
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });

    // Start polling Spark UI status
    checkSparkUIStatus();
    setInterval(checkSparkUIStatus, 10000); // poll every 10 seconds
});

function handleFileSelect(file) {
    const validTypes = [
        'text/csv',
        'application/vnd.ms-excel',
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    ];

    if (!validTypes.includes(file.type)) {
        alert('Please upload a CSV or Excel file');
        return;
    }

    currentFile = file;

    // Update UI
    document.getElementById('fileName').textContent = file.name;
    document.getElementById('fileSize').textContent = formatFileSize(file.size);
    document.getElementById('uploadArea').style.display = 'none';
    document.getElementById('uploadInfo').style.display = 'block';
}

function removeFile() {
    currentFile = null;
    document.getElementById('uploadArea').style.display = 'block';
    document.getElementById('uploadInfo').style.display = 'none';
}

// ========================================
// Analysis Function
// ========================================

async function analyzeFile() {
    if (!currentFile) {
        alert('Please select a file first');
        return;
    }

    // Show loading overlay
    const loadingOverlay = document.getElementById('loadingOverlay');
    const progressFill = document.getElementById('progressFill');
    const loadingStatus = document.getElementById('loadingStatus');
    
    loadingOverlay.style.display = 'flex';

    // Simulate analysis steps
    const steps = [
        { progress: 20, status: 'Reading file...' },
        { progress: 40, status: 'Cleaning data...' },
        { progress: 60, status: 'Analyzing genres...' },
        { progress: 80, status: 'Processing artists...' },
        { progress: 100, status: 'Generating insights...' }
    ];

    for (let step of steps) {
        await new Promise(resolve => setTimeout(resolve, 800));
        progressFill.style.width = step.progress + '%';
        loadingStatus.textContent = step.status;
    }

    // Send file to backend for analysis
    const formData = new FormData();
    formData.append('file', currentFile);
    
    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            throw new Error('Analysis failed');
        }
        
        const data = await response.json();
        loadingOverlay.style.display = 'none';
        displayAnalysisResults(data);
    } catch (error) {
        loadingOverlay.style.display = 'none';
        alert('Error analyzing file: ' + error.message + '. Please upload a valid Spotify dataset.');
    }
}

// ========================================
// Display Analysis Results
// ========================================

function displayAnalysisResults(data) {
    console.log('📊 displayAnalysisResults called with:', data);
    
    analysisData = data;

    // Show dashboard and insights sections FIRST
    const dashboardEl = document.getElementById('dashboard');
    const insightsEl = document.getElementById('insights');
    
    if (dashboardEl) {
        dashboardEl.style.display = 'block';
        console.log('✅ Dashboard section visible');
    }
    if (insightsEl) {
        insightsEl.style.display = 'block';
        console.log('✅ Insights section visible');
    }

    // Now update the content
    console.log('🔄 Updating dashboard...');
    updateDashboard();
    
    console.log('🔄 Updating insights...');
    updateInsights();
    
    // Scroll to dashboard
    console.log('📜 Scrolling to dashboard...');
    scrollToSection('dashboard');

    // If user had embedded Spark UI open previously, ensure iframe shows if available
    if (document.getElementById('sparkUiContainer') && document.getElementById('sparkUiContainer').style.display === 'block') {
        setSparkIframeSrc();
    }
    
    console.log('✅ displayAnalysisResults complete');
}

// ========================================
// Spark UI helpers
// ========================================

function setSparkBadge(status, url) {
    const badge = document.getElementById('sparkStatusBadge');
    if (!badge) return;
    if (status === 'available') {
        badge.textContent = 'Spark UI: available';
        badge.className = 'badge badge-success';
    } else if (status === 'unavailable') {
        badge.textContent = 'Spark UI: unavailable';
        badge.className = 'badge badge-danger';
    } else {
        badge.textContent = 'Spark UI: unknown';
        badge.className = 'badge badge-muted';
    }
    if (url) sparkUiUrl = url;
}

function checkSparkUIStatus() {
    fetch('/api/spark-ui')
        .then(resp => {
            if (!resp.ok) throw new Error('no backend');
            return resp.json();
        })
        .then(data => {
            if (data && data.spark_ui_url && data.status === 'available') {
                sparkUiAvailable = true;
                setSparkBadge('available', data.spark_ui_url);
            } else {
                sparkUiAvailable = false;
                setSparkBadge('unavailable', data.spark_ui_url || null);
            }
        })
        .catch(() => {
            sparkUiAvailable = false;
            setSparkBadge('unavailable', null);
        });
}

function startSpark() {
    fetch('/api/spark-start', { method: 'POST' })
        .then(resp => resp.json())
        .then(data => {
            if (data.status === 'started' || data.status === 'already_running') {
                setSparkBadge('available', data.spark_ui_url || 'http://localhost:4040');
                alert('Spark session started. Spark UI: ' + (data.spark_ui_url || 'http://localhost:4040'));
            } else {
                alert('Failed to start Spark session: ' + (data.error || JSON.stringify(data)));
            }
        })
        .catch(err => {
            alert('Error contacting backend: ' + err.message);
        });
}

function stopSpark() {
    fetch('/api/spark-stop', { method: 'POST' })
        .then(resp => resp.json())
        .then(data => {
            if (data.status === 'stopped') {
                setSparkBadge('unavailable', null);
                alert('Spark session stopped.');
            } else {
                alert('Failed to stop Spark session: ' + (data.error || JSON.stringify(data)));
            }
        })
        .catch(err => {
            alert('Error contacting backend: ' + err.message);
        });
}

function toggleSparkIframe() {
    const container = document.getElementById('sparkUiContainer');
    const iframe = document.getElementById('sparkIframe');
    const toggleBtn = document.getElementById('sparkEmbedToggle');
    if (!container || !iframe || !toggleBtn) return;

    if (container.style.display === 'block') {
        // Hide
        container.style.display = 'none';
        toggleBtn.textContent = 'Embed Spark UI';
        iframe.src = '';
    } else {
        // Show
        container.style.display = 'block';
        toggleBtn.textContent = 'Hide Spark UI';
        setSparkIframeSrc();
    }
}

function setSparkIframeSrc() {
    const iframe = document.getElementById('sparkIframe');
    if (!iframe) return;
    const url = sparkUiUrl || 'http://localhost:4040';
    try {
        iframe.src = url;
        // If embedding fails due to X-Frame-Options, instruct user after a short timeout
        setTimeout(() => {
            // If iframe contentWindow is null or location is blank, fallback
            try {
                const cw = iframe.contentWindow;
                if (!cw || cw.location.href === 'about:blank') {
                    // likely blocked; open new tab and notify
                    window.open(url, '_blank');
                    alert('Your browser blocked embedding the Spark UI. It has been opened in a new tab instead.');
                    // Hide iframe container
                    const container = document.getElementById('sparkUiContainer');
                    if (container) container.style.display = 'none';
                    const toggleBtn = document.getElementById('sparkEmbedToggle');
                    if (toggleBtn) toggleBtn.textContent = 'Embed Spark UI';
                }
            } catch (e) {
                // Accessing contentWindow may throw if cross-origin blocked
                window.open(url, '_blank');
                alert('Embedding the Spark UI was blocked by the browser. It has been opened in a new tab.');
                const container = document.getElementById('sparkUiContainer');
                if (container) container.style.display = 'none';
                const toggleBtn = document.getElementById('sparkEmbedToggle');
                if (toggleBtn) toggleBtn.textContent = 'Embed Spark UI';
            }
        }, 1500);
    } catch (err) {
        window.open(url, '_blank');
        alert('Unable to embed Spark UI — opened in a new tab.');
    }
}

// ========================================
// Dashboard Update Functions
// ========================================

function updateDashboard() {
    // Validate data structure before updating
    if (!analysisData || !analysisData.summary) {
        console.error('Invalid analysis data structure:', analysisData);
        return;
    }

    // Update stats cards with safe fallbacks
    document.getElementById('totalSongs').textContent = formatNumber(analysisData.summary.totalSongs || 0);
    document.getElementById('totalArtists').textContent = formatNumber(analysisData.summary.uniqueArtists || 0);
    document.getElementById('totalAlbums').textContent = formatNumber(analysisData.summary.uniqueAlbums || 0);
    document.getElementById('totalGenres').textContent = formatNumber(analysisData.summary.uniqueGenres || 0);
    document.getElementById('avgDuration').textContent = (analysisData.summary.avgDuration || 0).toFixed(2);
    document.getElementById('totalHours').textContent = (analysisData.summary.totalHours || 0).toFixed(2);

    // Animate stats
    animateStats();

    // Create charts
    createGenreChart();
    createArtistChart();
    createHourlyChart();
    createMonthlyChart();
}

function animateStats() {
    const statCards = document.querySelectorAll('.stat-card');
    statCards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        
        setTimeout(() => {
            card.style.transition = 'all 0.5s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, index * 100);
    });
}

// ========================================
// Chart Creation Functions
// ========================================

function createGenreChart() {
    const ctx = document.getElementById('genreChart').getContext('2d');
    
    if (charts.genreChart) {
        charts.genreChart.destroy();
    }

    // Check if genres data exists
    if (!analysisData.genres || analysisData.genres.length === 0) {
        console.warn('No genre data available');
        return;
    }

    charts.genreChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: analysisData.genres.map(g => g.name || 'Unknown'),
            datasets: [{
                label: 'Number of Songs',
                data: analysisData.genres.map(g => g.count || 0),
                backgroundColor: [
                    '#667eea', '#764ba2', '#f093fb', '#f5576c',
                    '#4facfe', '#00f2fe', '#43e97b', '#38f9d7',
                    '#fa709a', '#fee140'
                ],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'right',
                    labels: {
                        padding: 15,
                        font: { size: 12 }
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const label = context.label || '';
                            const value = context.parsed || 0;
                            const total = analysisData.summary.totalSongs || 1;
                            const percentage = ((value / total) * 100).toFixed(1);
                            return `${label}: ${value} songs (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
}

function createArtistChart() {
    const ctx = document.getElementById('artistChart').getContext('2d');
    
    if (charts.artistChart) {
        charts.artistChart.destroy();
    }

    // Check if artist data exists
    if (!analysisData.topArtists || analysisData.topArtists.length === 0) {
        console.warn('No artist data available');
        return;
    }

    charts.artistChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: analysisData.topArtists.map(a => a.name || 'Unknown'),
            datasets: [{
                label: 'Number of Songs',
                data: analysisData.topArtists.map(a => a.songs || 0),
                backgroundColor: 'rgba(29, 185, 84, 0.8)',
                borderColor: 'rgba(29, 185, 84, 1)',
                borderWidth: 1
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: { 
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `${context.parsed.x} songs`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    ticks: { precision: 0 },
                    title: {
                        display: true,
                        text: 'Number of Songs',
                        font: { size: 14, weight: 'bold' }
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: 'Artist Name',
                        font: { size: 14, weight: 'bold' }
                    }
                }
            }
        }
    });
}

function createHourlyChart() {
    const ctx = document.getElementById('hourlyChart').getContext('2d');
    
    if (charts.hourlyChart) {
        charts.hourlyChart.destroy();
    }

    // Check if hourly data exists
    if (!analysisData.trends || !analysisData.trends.hourly || analysisData.trends.hourly.length === 0) {
        console.warn('No hourly data available');
        return;
    }

    const hourlyData = analysisData.trends.hourly;
    const hours = hourlyData.map(d => d.hour);
    const counts = hourlyData.map(d => d.count);
    
    const colors = hours.map(hour => {
        if (hour >= 6 && hour < 12) return 'rgba(255, 179, 71, 0.8)'; // Morning
        if (hour >= 12 && hour < 18) return 'rgba(29, 185, 84, 0.8)'; // Afternoon
        if (hour >= 18 && hour < 22) return 'rgba(255, 107, 107, 0.8)'; // Evening
        return 'rgba(75, 0, 130, 0.8)'; // Night
    });

    charts.hourlyChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: hours.map(h => `${h}:00`),
            datasets: [{
                label: 'Songs Played',
                data: counts,
                backgroundColor: colors,
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: { 
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `${context.parsed.y} songs`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Hour of Day',
                        font: { size: 14, weight: 'bold' }
                    }
                },
                y: {
                    beginAtZero: true,
                    ticks: { precision: 0 },
                    title: {
                        display: true,
                        text: 'Number of Songs',
                        font: { size: 14, weight: 'bold' }
                    }
                }
            }
        }
    });
}

function createMonthlyChart() {
    const ctx = document.getElementById('monthlyChart').getContext('2d');
    
    if (charts.monthlyChart) {
        charts.monthlyChart.destroy();
    }

    // Check if monthly data exists
    if (!analysisData.trends || !analysisData.trends.monthly || analysisData.trends.monthly.length === 0) {
        console.warn('No monthly data available');
        return;
    }

    const monthlyData = analysisData.trends.monthly;
    const labels = monthlyData.map(d => d.month);
    const counts = monthlyData.map(d => d.count);

    charts.monthlyChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Songs Listened',
                data: counts,
                borderColor: 'rgba(29, 185, 84, 1)',
                backgroundColor: 'rgba(29, 185, 84, 0.1)',
                fill: true,
                tension: 0.4,
                pointBackgroundColor: 'rgba(29, 185, 84, 1)',
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointRadius: 5,
                pointHoverRadius: 7
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: { 
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `${context.parsed.y} songs`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Month',
                        font: { size: 14, weight: 'bold' }
                    }
                },
                y: {
                    beginAtZero: true,
                    ticks: { precision: 0 },
                    title: {
                        display: true,
                        text: 'Number of Songs',
                        font: { size: 14, weight: 'bold' }
                    }
                }
            }
        }
    });
}

// ========================================
// Insights Update Functions
// ========================================

function updateInsights() {
    try {
        console.log('🔍 updateInsights called');
        console.log('   analysisData:', analysisData);
        
        // Validate data exists
        if (!analysisData || !analysisData.genres || !analysisData.topArtists || !analysisData.summary) {
            console.warn('❌ Insufficient data for insights');
            return;
        }

        console.log('✅ Data validation passed');

        // Top genre
        if (analysisData.genres.length > 0) {
            const topGenre = analysisData.genres[0];
            const percentage = ((topGenre.count / analysisData.summary.totalSongs) * 100).toFixed(1);
            const genreText = `${topGenre.name} dominates with ${topGenre.count} songs (${percentage}% of your playlist)`;
            console.log('📊 Setting topGenreInsight:', genreText);
            const genreEl = document.getElementById('topGenreInsight');
            if (genreEl) {
                genreEl.textContent = genreText;
                console.log('✅ topGenreInsight updated');
            } else {
                console.error('❌ topGenreInsight element not found!');
            }
        }

        // Top artist
        if (analysisData.topArtists.length > 0) {
            const topArtist = analysisData.topArtists[0];
            const artistText = `${topArtist.name} with ${topArtist.songs} songs in your playlist`;
            console.log('🎤 Setting topArtistInsight:', artistText);
            const artistEl = document.getElementById('topArtistInsight');
            if (artistEl) {
                artistEl.textContent = artistText;
                console.log('✅ topArtistInsight updated');
            } else {
                console.error('❌ topArtistInsight element not found!');
            }
        }

        // Peak hour (if available)
        const peakEl = document.getElementById('peakHourInsight');
        if (analysisData.trends && analysisData.trends.hourly && analysisData.trends.hourly.length > 0) {
            const hourlyData = analysisData.trends.hourly;
            const peakHour = hourlyData.reduce((max, curr) => curr.count > max.count ? curr : max, hourlyData[0]);
            const peakHourLabel = peakHour.hour < 12 ? 'Morning' : peakHour.hour < 18 ? 'Afternoon' : peakHour.hour < 22 ? 'Evening' : 'Night';
            const peakText = `${peakHour.hour}:00 (${peakHourLabel}) with ${peakHour.count} songs`;
            console.log('🕐 Setting peakHourInsight:', peakText);
            if (peakEl) peakEl.textContent = peakText;
        } else {
            console.log('⚠️ No hourly data available');
            if (peakEl) peakEl.textContent = 'No listening time data available';
        }

        // Generate recommendations
        console.log('📝 Generating recommendations...');
        generateRecommendations();
        
        console.log('✅ updateInsights complete');
    } catch (error) {
        console.error('❌ Error in updateInsights:', error);
        console.error(error.stack);
    }
}

function generateRecommendations() {
    try {
        const recommendationList = document.getElementById('recommendationList');
        if (!recommendationList || !analysisData) return;

        const recommendations = [];
        
        // Genre recommendation
        if (analysisData.genres && analysisData.genres.length > 0) {
            recommendations.push({
                icon: '🎸',
                text: `You love ${analysisData.genres[0].name}! Try exploring similar artists in this genre.`
            });
        }
        
        // Listening time recommendation (if available)
        if (analysisData.trends && analysisData.trends.hourly && analysisData.trends.hourly.length > 0) {
            recommendations.push({
                icon: '🕐',
                text: `Your peak listening time is in the ${getPeakTimeOfDay()}. Perfect time for new music discovery!`
            });
        }
        
        // Artist diversity recommendation
        if (analysisData.summary && analysisData.summary.uniqueArtists) {
            recommendations.push({
                icon: '🎵',
                text: `With ${analysisData.summary.uniqueArtists} artists, you have diverse taste! Consider creating themed playlists.`
            });
        }
        
        // Duration recommendation
        if (analysisData.summary && analysisData.summary.avgDuration) {
            const avgMinutes = (analysisData.summary.avgDuration / 60).toFixed(1);
            recommendations.push({
                icon: '💿',
                text: `Average song length is ${avgMinutes} minutes. Great for ${getSuggestedActivity()}.`
            });
        }

        recommendationList.innerHTML = recommendations.map(rec => `
            <div class="recommendation-item">
                <span style="font-size: 1.5rem; margin-right: 10px;">${rec.icon}</span>
                <span>${rec.text}</span>
            </div>
        `).join('');
    } catch (error) {
        console.error('Error in generateRecommendations:', error);
    }
}

function getPeakTimeOfDay() {
    try {
        if (!analysisData.trends || !analysisData.trends.hourly || analysisData.trends.hourly.length === 0) {
            return 'various times';
        }
        const peakHour = analysisData.trends.hourly.reduce((max, curr) => curr.count > max.count ? curr : max, analysisData.trends.hourly[0]);
        if (peakHour.hour < 12) return 'morning';
        if (peakHour.hour < 18) return 'afternoon';
        if (peakHour.hour < 22) return 'evening';
        return 'night';
    } catch {
        return 'various times';
    }
}

function getSuggestedActivity() {
    try {
        const avgDurationMinutes = analysisData.summary.avgDuration / 60;
        if (avgDurationMinutes < 3) return 'quick workouts';
        if (avgDurationMinutes < 4) return 'commutes and study sessions';
        return 'deep focus and relaxation';
    } catch {
        return 'various activities';
    }
}

// ========================================
// Export Functions
// ========================================

function exportCSV() {
    if (!analysisData) {
        alert('No data to export. Please analyze a playlist first.');
        return;
    }
    
    let csv = 'Genre,Song Count,Percentage\n';
    analysisData.genres.forEach(genre => {
        const percentage = ((genre.count / analysisData.summary.totalSongs) * 100).toFixed(2);
        csv += `${genre.name},${genre.count},${percentage}%\n`;
    });

    csv += '\nArtist,Song Count\n';
    analysisData.topArtists.forEach(artist => {
        csv += `${artist.name},${artist.songs}\n`;
    });

    downloadFile(csv, 'playlist_analysis.csv', 'text/csv');
}

function exportJSON() {
    if (!analysisData) {
        alert('No data to export. Please analyze a playlist first.');
        return;
    }
    
    const json = JSON.stringify(analysisData, null, 2);
    downloadFile(json, 'playlist_analysis.json', 'application/json');
}

function downloadFile(content, filename, mimeType) {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

// ========================================
// Initialization
// ========================================

// Open Spark UI helper: queries backend for URL then opens it (fallback to localhost:4040)
function openSparkUI() {
    // Try to get the Spark UI URL from the backend
    fetch('/api/spark-ui')
        .then(response => {
            if (!response.ok) throw new Error('No backend response');
            return response.json();
        })
        .then(data => {
            const url = (data && data.spark_ui_url) ? data.spark_ui_url : 'http://localhost:4040';
            window.open(url, '_blank');
        })
        .catch(() => {
            // Fallback: open the default Spark UI port
            window.open('http://localhost:4040', '_blank');
        });
}

console.log('🎵 Spotify Playlist Analyzer initialized!');
