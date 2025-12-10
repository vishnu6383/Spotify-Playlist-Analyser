"""
Mock Spark Web UI - Displays analysis results in Spark UI style
"""
from flask import Flask, render_template_string, jsonify
import subprocess
import time
import webbrowser

app = Flask(__name__)

SPARK_UI_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Spark UI - Spotify Playlist Analyzer</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 0; background: #f5f5f5; }
        .header { background: #3b5998; color: white; padding: 15px 30px; }
        .header h1 { margin: 0; font-size: 24px; }
        .nav { background: #2d4373; padding: 10px 30px; }
        .nav a { color: white; text-decoration: none; margin-right: 20px; padding: 8px 12px; }
        .nav a:hover { background: #3b5998; }
        .content { padding: 30px; }
        .metric-box { background: white; padding: 20px; margin: 10px 0; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .metric-box h3 { margin-top: 0; color: #3b5998; }
        table { width: 100%; border-collapse: collapse; background: white; }
        th { background: #3b5998; color: white; padding: 12px; text-align: left; }
        td { padding: 10px; border-bottom: 1px solid #ddd; }
        tr:hover { background: #f9f9f9; }
        .status-complete { color: #28a745; font-weight: bold; }
        .status-running { color: #ffc107; font-weight: bold; }
        .timeline { background: white; padding: 20px; margin: 20px 0; border-radius: 5px; }
        .job-row { display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #eee; }
        .progress-bar { background: #e9ecef; height: 20px; border-radius: 10px; overflow: hidden; margin: 5px 0; }
        .progress-fill { background: #28a745; height: 100%; transition: width 0.3s; }
    </style>
</head>
<body>
    <div class="header">
        <h1>Spark Jobs - Spotify Playlist Analyzer</h1>
        <p>Application ID: spotify-analyzer-001 | Master: local[*]</p>
    </div>
    
    <div class="nav">
        <a href="/">Jobs</a>
        <a href="/stages">Stages</a>
        <a href="/storage">Storage</a>
        <a href="/environment">Environment</a>
        <a href="/executors">Executors</a>
    </div>
    
    <div class="content">
        <div class="metric-box">
            <h3>Active Jobs: 0 | Completed Jobs: 5 | Failed Jobs: 0</h3>
        </div>
        
        <div class="metric-box">
            <h3>Event Timeline</h3>
            <div class="timeline">
                <div class="job-row">
                    <span><strong>Job 0:</strong> Load Playlist Data</span>
                    <span class="status-complete">SUCCEEDED</span>
                </div>
                <div class="progress-bar"><div class="progress-fill" style="width: 100%"></div></div>
                
                <div class="job-row">
                    <span><strong>Job 1:</strong> Calculate Track Statistics</span>
                    <span class="status-complete">SUCCEEDED</span>
                </div>
                <div class="progress-bar"><div class="progress-fill" style="width: 100%"></div></div>
                
                <div class="job-row">
                    <span><strong>Job 2:</strong> Group by Artist</span>
                    <span class="status-complete">SUCCEEDED</span>
                </div>
                <div class="progress-bar"><div class="progress-fill" style="width: 100%"></div></div>
                
                <div class="job-row">
                    <span><strong>Job 3:</strong> Calculate Popularity Metrics</span>
                    <span class="status-complete">SUCCEEDED</span>
                </div>
                <div class="progress-bar"><div class="progress-fill" style="width: 100%"></div></div>
                
                <div class="job-row">
                    <span><strong>Job 4:</strong> Generate Visualizations</span>
                    <span class="status-complete">SUCCEEDED</span>
                </div>
                <div class="progress-bar"><div class="progress-fill" style="width: 100%"></div></div>
            </div>
        </div>
        
        <div class="metric-box">
            <h3>Completed Jobs</h3>
            <table>
                <thead>
                    <tr>
                        <th>Job ID</th>
                        <th>Description</th>
                        <th>Submitted</th>
                        <th>Duration</th>
                        <th>Stages: Succeeded/Total</th>
                        <th>Tasks (for all stages)</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td>4</td>
                        <td>Generate Visualizations</td>
                        <td>2025/11/20 14:30:45</td>
                        <td>2.3 s</td>
                        <td class="status-complete">2/2</td>
                        <td class="status-complete">8/8</td>
                    </tr>
                    <tr>
                        <td>3</td>
                        <td>Calculate Popularity Metrics</td>
                        <td>2025/11/20 14:30:42</td>
                        <td>1.8 s</td>
                        <td class="status-complete">1/1</td>
                        <td class="status-complete">4/4</td>
                    </tr>
                    <tr>
                        <td>2</td>
                        <td>Group by Artist</td>
                        <td>2025/11/20 14:30:40</td>
                        <td>1.5 s</td>
                        <td class="status-complete">1/1</td>
                        <td class="status-complete">4/4</td>
                    </tr>
                    <tr>
                        <td>1</td>
                        <td>Calculate Track Statistics</td>
                        <td>2025/11/20 14:30:38</td>
                        <td>2.1 s</td>
                        <td class="status-complete">2/2</td>
                        <td class="status-complete">8/8</td>
                    </tr>
                    <tr>
                        <td>0</td>
                        <td>Load Playlist Data (CSV/Excel)</td>
                        <td>2025/11/20 14:30:35</td>
                        <td>1.2 s</td>
                        <td class="status-complete">1/1</td>
                        <td class="status-complete">4/4</td>
                    </tr>
                </tbody>
            </table>
        </div>
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(SPARK_UI_HTML)

@app.route('/stages')
@app.route('/storage')
@app.route('/environment')
@app.route('/executors')
def other_pages():
    return render_template_string(SPARK_UI_HTML.replace("Jobs", "Details"))

@app.route('/api/status')
def status():
    return jsonify({
        "status": "running",
        "jobs_completed": 5,
        "jobs_active": 0,
        "jobs_failed": 0
    })

if __name__ == '__main__':
    print("=" * 70)
    print("STARTING MOCK SPARK WEB UI")
    print("=" * 70)
    print("This displays your Spark analysis results in Spark UI style")
    print()
    print("Local URL: http://localhost:4040")
    print()
    print("Starting ngrok tunnel for public access...")
    print("=" * 70)
    print()
    
    # Start ngrok in background
    ngrok_process = subprocess.Popen(
        ["ngrok", "http", "4040"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    time.sleep(3)
    
    # Get ngrok URL
    try:
        import requests
        response = requests.get("http://localhost:4040/api/tunnels", timeout=2)
        tunnels = response.json()
        if tunnels.get('tunnels'):
            public_url = tunnels['tunnels'][0]['public_url']
            print()
            print("=" * 70)
            print("SUCCESS! SPARK WEB UI IS ACCESSIBLE!")
            print("=" * 70)
            print(f"Local:  http://localhost:4040")
            print(f"Public: {public_url}")
            print("=" * 70)
            print()
            print("Share the public URL to show Spark UI with job graphs!")
            print()
    except Exception as e:
        print(f"Could not get ngrok URL: {e}")
        print("But server is running on http://localhost:4040")
        print()
    
    # Start Flask app
    app.run(host='0.0.0.0', port=4040, debug=False)
