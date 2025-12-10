"""
Flask Backend API for Spotify Playlist Analyzer
================================================
This Flask app serves the frontend and provides API endpoints
for uploading and analyzing playlist data.

Run with: python app.py
"""

import os
import sys
import subprocess
import shutil

try:
    from flask import Flask, render_template, request, jsonify, send_from_directory
    from flask_cors import CORS
    from werkzeug.utils import secure_filename
except Exception as e:
    print("\nERROR: Missing required packages to run the backend.\n")
    print("Please install the required Python packages and try again. Example:")
    print("    pip install -r ../requirements.txt\n")
    print(f"(Import error details: {e})\n")

    # Attempt a minimal fallback: serve the frontend directory using Python's built-in HTTP server
    try:
        from http.server import SimpleHTTPRequestHandler, HTTPServer
        frontend_dir = os.path.join(os.path.dirname(__file__), '..', 'frontend')
        print(f"Attempting to serve static frontend from: {frontend_dir} on http://localhost:5000")
        os.chdir(frontend_dir)
        server = HTTPServer(('0.0.0.0', 5000), SimpleHTTPRequestHandler)
        print("Fallback static server started. Note: API endpoints will be unavailable until you install Flask.")
        server.serve_forever()
    except Exception as se:
        print(f"Fallback static server failed to start: {se}")
        # Re-raise original import error so the caller sees the full stack
        raise
import os
import sys
import pandas as pd
import json

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

# Try to import analyzer and connect to existing Spark session
try:
    from spotify_analyzer import SpotifyPlaylistAnalyzer
    ANALYZER_AVAILABLE = True
except ImportError:
    ANALYZER_AVAILABLE = False

# Delay Spark initialization - only connect when needed
SPARK_AVAILABLE = False
spark = None

def get_spark_session():
    """Get or create Spark session on demand."""
    global spark, SPARK_AVAILABLE
    
    if spark is not None:
        return spark
    
    try:
        from pyspark.sql import SparkSession
        print("🔥 Initializing Spark session...")
        spark = SparkSession.builder \
            .appName("SpotifyAnalyzer") \
            .master("local[*]") \
            .config("spark.ui.port", "4040") \
            .config("spark.driver.host", "localhost") \
            .config("spark.driver.bindAddress", "127.0.0.1") \
            .config("spark.sql.warehouse.dir", "file:///C:/tmp/spark-warehouse") \
            .getOrCreate()
        SPARK_AVAILABLE = True
        print("✅ Spark session created")
        print("🌐 Spark Web UI: http://localhost:4040")
        return spark
    except Exception as e:
        SPARK_AVAILABLE = False
        spark = None
        print(f"⚠️ Spark initialization failed: {e}")
        return None

print("⚡ Flask starting - Spark will initialize on first analysis")

# Lazy initialization - create Spark session on first use instead of at startup
# This avoids the Windows py4j KeyboardInterrupt issue during backend launch
analyzer_instance = None
analyzer_error_message = None

app = Flask(__name__, 
            static_folder='../frontend',
            template_folder='../frontend')
CORS(app)

# Configuration
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'data', 'uploads')
ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Serve the frontend."""
    return send_from_directory('../frontend', 'index.html')


@app.route('/favicon.ico')
def favicon():
    """Serve favicon or return 204 if not found."""
    try:
        return send_from_directory('../frontend', 'favicon.ico')
    except:
        return '', 204


@app.route('/<path:path>')
def serve_static(path):
    """Serve static files."""
    return send_from_directory('../frontend', path)


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    # Check Java availability (required by PySpark)
    java_info = {'installed': False, 'version': None}
    try:
        java_path = shutil.which('java')
        if java_path:
            # run java -version
            proc = subprocess.run(['java', '-version'], capture_output=True, text=True)
            java_info['installed'] = True
            # java -version prints to stderr
            java_info['version'] = (proc.stderr or proc.stdout).splitlines()[0]
    except Exception:
        pass

    return jsonify({
        'status': 'healthy',
        'analyzer_available': ANALYZER_AVAILABLE,
        'spark_session_active': True if analyzer_instance and getattr(analyzer_instance, 'spark', None) else False,
        'spark_ui_url': (analyzer_instance.spark.sparkContext.uiWebUrl if analyzer_instance and getattr(analyzer_instance, 'spark', None) else 'http://localhost:4040'),
        'analyzer_error': analyzer_error_message,
        'java': java_info,
        'version': '1.0.0'
    })


@app.route('/api/spark-ui', methods=['GET'])
def get_spark_ui():
    """Get Spark Web UI URL."""
    # If we have an analyzer instance with an active Spark session, try to return its uiWebUrl
    if analyzer_instance and getattr(analyzer_instance, 'spark', None):
        try:
            ui_url = analyzer_instance.spark.sparkContext.uiWebUrl
            if ui_url:
                return jsonify({'spark_ui_url': ui_url, 'status': 'available'})
        except Exception:
            pass

    # Fallbacks
    fallback_url = 'http://localhost:4040'
    return jsonify({
        'spark_ui_url': fallback_url,
        'status': 'available' if ANALYZER_AVAILABLE else 'unavailable'
    })


@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle file upload."""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Please upload CSV or Excel file'}), 400
    
    try:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        return jsonify({
            'success': True,
            'filename': filename,
            'filepath': filepath,
            'size': os.path.getsize(filepath)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/analyze', methods=['POST'])
def analyze_playlist():
    """Analyze the uploaded playlist."""
    import traceback
    
    # Check if file was uploaded
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Save uploaded file temporarily
    upload_dir = os.path.join(os.path.dirname(__file__), '..', 'data', 'uploads')
    os.makedirs(upload_dir, exist_ok=True)
    
    filepath = os.path.join(upload_dir, file.filename)
    
    try:
        file.save(filepath)
        print(f"✅ File saved to: {filepath}")
        print(f"   File size: {os.path.getsize(filepath)} bytes")
        
        # Use Spark-based analysis if available, otherwise fall back to pandas
        print(f"🔄 Starting analysis...")
        if SPARK_AVAILABLE:
            print(f"🔥 Using Spark session from http://localhost:4040")
            result = analyze_with_spark(filepath)
        else:
            print(f"📊 Using pandas (Spark not available)")
            result = analyze_with_pandas(filepath)
        print(f"✅ Analysis complete!")
        return jsonify(result)
    
    except Exception as e:
        error_trace = traceback.format_exc()
        print(f"❌ Error during analysis:")
        print(error_trace)
        return jsonify({
            'error': str(e),
            'traceback': error_trace
        }), 500
    finally:
        # Clean up uploaded file
        if os.path.exists(filepath):
            try:
                os.remove(filepath)
                print(f"🗑️  Cleaned up temporary file")
            except Exception as cleanup_error:
                print(f"⚠️  Failed to clean up file: {cleanup_error}")


def analyze_with_pyspark(filepath):
    """Analyze playlist using PySpark."""
    import traceback
    
    # Prefer using the long-lived analyzer_instance so the SparkSession
    # (and Spark Web UI) stays active between requests. If it's not present,
    # create a temporary analyzer for this request.
    local_analyzer = None
    use_instance = analyzer_instance is not None
    if use_instance:
        analyzer = analyzer_instance
    else:
        print("🔧 Creating new SpotifyPlaylistAnalyzer instance...")
        try:
            local_analyzer = SpotifyPlaylistAnalyzer(app_name="FlaskAnalyzer")
            analyzer = local_analyzer
        except Exception as init_error:
            print(f"❌ Failed to create analyzer: {init_error}")
            traceback.print_exc()
            raise

    try:
        # Determine file format
        file_format = 'csv' if filepath.endswith('.csv') else 'excel'
        print(f"📂 Loading {file_format} file: {filepath}")

        # Load and analyze data
        analyzer.load_data(filepath, file_format=file_format)
        print(f"✅ Data loaded successfully")
        
        analyzer.clean_data()
        print(f"✅ Data cleaned successfully")

        # Get all analyses
        print(f"📊 Getting summary stats...")
        summary = analyzer.get_summary_stats()
        
        print(f"📊 Analyzing genre distribution...")
        genres = analyzer.analyze_genre_distribution()
        
        print(f"🎤 Analyzing top artists...")
        artists = analyzer.analyze_top_artists(top_n=10)
        
        print(f"⏱️  Analyzing duration stats...")
        duration = analyzer.analyze_duration_stats()
        
        print(f"📈 Analyzing listening trends...")
        trends = analyzer.analyze_listening_trends()

        # Convert to JSON-serializable format
        result = {
            'summary': summary,
            'genres': genres.to_dict('records'),
            'topArtists': artists.to_dict('records'),
            'duration': duration,
            'trends': {}
        }

        if trends:
            if 'hourly' in trends:
                result['trends']['hourly'] = trends['hourly'].to_dict('records')
            if 'monthly' in trends:
                result['trends']['monthly'] = trends['monthly'].to_dict('records')

        print(f"✅ Analysis complete - returning results")
        return result

    except Exception as e:
        print(f"❌ Error during PySpark analysis: {e}")
        traceback.print_exc()
        raise
    finally:
        # Only stop the analyzer if it was created locally for this request
        if local_analyzer is not None:
            print(f"🛑 Stopping temporary analyzer...")
            try:
                local_analyzer.stop()
            except Exception as stop_error:
                print(f"⚠️  Error stopping analyzer: {stop_error}")


def analyze_with_spark(filepath):
    """Analyze playlist using Spark session (initialized on demand)."""
    global spark
    
    # Get or create Spark session
    spark = get_spark_session()
    
    if spark is None:
        print("⚠️ Spark not available, falling back to pandas")
        return analyze_with_pandas(filepath)
    
    try:
        print(f"🔥 Using Spark for analysis: {filepath}")
        
        # Read file with Spark
        if filepath.endswith('.csv'):
            sdf = spark.read.csv(filepath, header=True, inferSchema=True)
        else:
            # Spark doesn't read Excel natively, use pandas then convert
            import pandas as pd
            pdf = pd.read_excel(filepath)
            sdf = spark.createDataFrame(pdf)
        
        print(f"📊 Loaded {sdf.count()} rows with Spark")
        
        # Calculate summary stats
        total_songs = sdf.count()
        unique_artists = sdf.select('artist').distinct().count() if 'artist' in sdf.columns else 0
        unique_albums = sdf.select('album').distinct().count() if 'album' in sdf.columns else 0
        unique_genres = sdf.select('genre').distinct().count() if 'genre' in sdf.columns else 0
        
        # Calculate duration stats
        from pyspark.sql.functions import avg, sum as spark_sum
        if 'duration_ms' in sdf.columns:
            avg_duration = sdf.select(avg('duration_ms')).collect()[0][0] / 1000 if sdf.count() > 0 else 0
            total_duration = sdf.select(spark_sum('duration_ms')).collect()[0][0] / (1000 * 60 * 60) if sdf.count() > 0 else 0
        elif 'duration_minutes' in sdf.columns:
            avg_duration = sdf.select(avg('duration_minutes')).collect()[0][0] * 60 if sdf.count() > 0 else 0
            total_duration = sdf.select(spark_sum('duration_minutes')).collect()[0][0] / 60 if sdf.count() > 0 else 0
        else:
            avg_duration = 0
            total_duration = 0
        
        summary = {
            'totalSongs': total_songs,
            'uniqueArtists': unique_artists,
            'uniqueAlbums': unique_albums,
            'uniqueGenres': unique_genres,
            'avgDuration': round(avg_duration, 2) if avg_duration else 0,
            'totalHours': round(total_duration, 2) if total_duration else 0
        }
        
        # Genre distribution using Spark SQL
        genres = []
        if 'genre' in sdf.columns:
            genre_counts = sdf.groupBy('genre').count().orderBy('count', ascending=False).limit(10).collect()
            genres = [{'name': row['genre'], 'count': int(row['count'])} for row in genre_counts]
        
        # Top artists
        top_artists = []
        if 'artist' in sdf.columns:
            artist_counts = sdf.groupBy('artist').count().orderBy('count', ascending=False).limit(10).collect()
            top_artists = [{'name': row['artist'], 'songs': int(row['count'])} for row in artist_counts]
        
        # Duration stats
        duration = {
            'avgDuration': round(avg_duration, 2) if avg_duration else 0,
            'totalHours': round(total_duration, 2) if total_duration else 0
        }
        
        # Audio features (if available)
        audio_features = {}
        feature_cols = ['acousticness', 'danceability', 'energy', 'instrumentalness', 'liveness', 'speechiness', 'valence']
        for col in feature_cols:
            if col in sdf.columns:
                avg_val = sdf.select(avg(col)).collect()[0][0]
                audio_features[col] = round(avg_val, 3) if avg_val else 0
        
        # Trends (hourly and monthly)
        trends = {'hourly': [], 'monthly': []}
        
        if 'listened_at' in sdf.columns:
            try:
                from pyspark.sql.functions import hour, month, to_timestamp
                
                # Convert to timestamp
                sdf = sdf.withColumn('timestamp', to_timestamp('listened_at'))
                
                # Hourly pattern
                hourly_df = sdf.withColumn('hour', hour('timestamp')) \
                    .groupBy('hour').count().orderBy('hour').collect()
                trends['hourly'] = [{'hour': int(row['hour']), 'count': int(row['count'])} for row in hourly_df if row['hour'] is not None]
                print(f"📊 Hourly data: {len(trends['hourly'])} hours")
                
                # Monthly pattern
                monthly_df = sdf.withColumn('month', month('timestamp')) \
                    .groupBy('month').count().orderBy('month').collect()
                month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
                trends['monthly'] = [{'month': month_names[int(row['month'])-1], 'count': int(row['count'])} for row in monthly_df if row['month'] is not None]
                print(f"📊 Monthly data: {len(trends['monthly'])} months")
            except Exception as e:
                print(f"⚠️ Error parsing trends with Spark: {e}")
        
        result = {
            'summary': summary,
            'genres': genres,
            'topArtists': top_artists,
            'duration': duration,
            'audioFeatures': audio_features,
            'trends': trends
        }
        
        print(f"✅ Spark analysis complete: {total_songs} songs, {unique_artists} artists")
        return result
        
    except Exception as e:
        print(f"❌ Error during Spark analysis: {e}")
        import traceback
        traceback.print_exc()
        print("⚠️ Falling back to pandas")
        return analyze_with_pandas(filepath)


def analyze_with_pandas(filepath):
    """Analyze playlist using pandas (fallback when Spark unavailable)."""
    try:
        # Read CSV or Excel
        if filepath.endswith('.csv'):
            df = pd.read_csv(filepath)
        else:
            df = pd.read_excel(filepath)
        
        print(f"📊 Loaded {len(df)} rows")
        
        # Calculate summary stats
        total_songs = len(df)
        unique_artists = df['artist'].nunique() if 'artist' in df.columns else 0
        unique_albums = df['album'].nunique() if 'album' in df.columns else 0
        unique_genres = df['genre'].nunique() if 'genre' in df.columns else 0
        
        # Calculate duration stats
        if 'duration_ms' in df.columns:
            avg_duration = df['duration_ms'].mean() / 1000  # seconds
            total_duration = df['duration_ms'].sum() / (1000 * 60 * 60)  # hours
        elif 'duration_minutes' in df.columns:
            avg_duration = df['duration_minutes'].mean() * 60  # convert to seconds
            total_duration = df['duration_minutes'].sum() / 60  # convert to hours
        else:
            avg_duration = 0
            total_duration = 0
        
        summary = {
            'totalSongs': total_songs,
            'uniqueArtists': unique_artists,
            'uniqueAlbums': unique_albums,
            'uniqueGenres': unique_genres,
            'avgDuration': round(avg_duration, 2),
            'totalHours': round(total_duration, 2)
        }
        
        # Genre distribution
        genres = []
        if 'genre' in df.columns:
            genre_counts = df['genre'].value_counts().head(10)
            genres = [{'name': genre, 'count': int(count)} for genre, count in genre_counts.items()]
        
        # Top artists
        top_artists = []
        if 'artist' in df.columns:
            artist_counts = df['artist'].value_counts().head(10)
            top_artists = [{'name': artist, 'songs': int(count)} for artist, count in artist_counts.items()]
        
        # Duration stats
        duration = {
            'avgDuration': round(avg_duration, 2),
            'totalHours': round(total_duration, 2)
        }
        
        # Audio features (if available)
        audio_features = {}
        feature_cols = ['acousticness', 'danceability', 'energy', 'instrumentalness', 'liveness', 'speechiness', 'valence']
        for col in feature_cols:
            if col in df.columns:
                audio_features[col] = round(df[col].mean(), 3)
        
        # Trends (hourly and monthly)
        trends = {'hourly': [], 'monthly': []}
        
        if 'listened_at' in df.columns:
            try:
                df['listened_at'] = pd.to_datetime(df['listened_at'])
                
                # Hourly pattern
                df['hour'] = df['listened_at'].dt.hour
                hourly = df['hour'].value_counts().sort_index()
                trends['hourly'] = [{'hour': int(h), 'count': int(c)} for h, c in hourly.items()]
                print(f"📊 Hourly data: {len(trends['hourly'])} hours")
                
                # Monthly pattern
                df['month'] = df['listened_at'].dt.month
                monthly = df['month'].value_counts().sort_index()
                month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
                trends['monthly'] = [{'month': month_names[int(m)-1], 'count': int(c)} for m, c in monthly.items()]
                print(f"📊 Monthly data: {len(trends['monthly'])} months")
            except Exception as e:
                print(f"⚠️ Error parsing trends: {e}")
        
        result = {
            'summary': summary,
            'genres': genres,
            'topArtists': top_artists,
            'duration': duration,
            'trends': trends,
            'audioFeatures': audio_features
        }
        
        print(f"✅ Analysis complete: {total_songs} songs, {unique_artists} artists")
        return result
        
    except Exception as e:
        print(f"❌ Error in pandas analysis: {e}")
        import traceback
        traceback.print_exc()
        raise


def get_demo_analysis():
    """Analyze the default large_spotify_dataset.csv file."""
    default_file = os.path.join(os.path.dirname(__file__), '..', 'large_spotify_dataset.csv')
    
    if not os.path.exists(default_file):
        return None
    
    try:
        # Read CSV with pandas and generate analysis
        df = pd.read_csv(default_file)
        
        # Calculate summary stats
        total_songs = len(df)
        unique_artists = df['artist'].nunique() if 'artist' in df.columns else 0
        unique_albums = df['album'].nunique() if 'album' in df.columns else 0
        unique_genres = df['genre'].nunique() if 'genre' in df.columns else 0
        
        # Calculate duration stats
        if 'duration_ms' in df.columns:
            avg_duration = df['duration_ms'].mean() / 1000  # seconds
            total_duration = df['duration_ms'].sum() / (1000 * 60 * 60)  # hours
        else:
            avg_duration = 0
            total_duration = 0
        
        summary = {
            'totalSongs': total_songs,
            'uniqueArtists': unique_artists,
            'uniqueAlbums': unique_albums,
            'uniqueGenres': unique_genres,
            'avgDuration': round(avg_duration, 2),
            'totalHours': round(total_duration, 2)
        }
        
        # Genre distribution
        genres = []
        if 'genre' in df.columns:
            genre_counts = df['genre'].value_counts().head(10)
            genres = [{'name': genre, 'count': int(count)} for genre, count in genre_counts.items()]
        
        # Top artists
        top_artists = []
        if 'artist' in df.columns:
            artist_counts = df['artist'].value_counts().head(10)
            top_artists = [{'name': artist, 'songs': int(count)} for artist, count in artist_counts.items()]
        
        # Duration stats
        duration = {
            'avgDuration': round(avg_duration, 2),
            'totalHours': round(total_duration, 2)
        }
        
        # Trends (simplified)
        trends = {'hourly': [], 'monthly': []}
        
        return {
            'summary': summary,
            'genres': genres,
            'topArtists': top_artists,
            'duration': duration,
            'trends': trends
        }
    except Exception as e:
        print(f"Error analyzing default file: {e}")
        return None


@app.route('/api/demo', methods=['GET'])
def get_demo_data():
    """Return analysis of the default dataset."""
    result = get_demo_analysis()
    if result:
        return jsonify(result)
    else:
        return jsonify({
            'error': 'Default dataset not found',
            'message': 'Please upload your own Spotify playlist data (CSV/Excel)'
        }), 404


@app.route('/api/spark-start', methods=['POST'])
def api_spark_start():
    """Start a background Spark session (if analyzer not already running)."""
    global analyzer_instance
    if analyzer_instance and getattr(analyzer_instance, 'spark', None):
        return jsonify({'status': 'already_running', 'spark_ui_url': analyzer_instance.spark.sparkContext.uiWebUrl})

    try:
        analyzer_instance = SpotifyPlaylistAnalyzer(app_name='FlaskBackground')
        ui_url = analyzer_instance.spark.sparkContext.uiWebUrl if analyzer_instance and analyzer_instance.spark else 'http://localhost:4040'
        return jsonify({'status': 'started', 'spark_ui_url': ui_url})
    except Exception as e:
        return jsonify({'status': 'error', 'error': str(e)}), 500


@app.route('/api/spark-ui', methods=['GET'])
def api_spark_ui():
    """Check if Spark UI is available."""
    try:
        # Try to connect to Spark UI on port 4040
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex(('localhost', 4040))
        sock.close()
        
        if result == 0:
            return jsonify({
                'status': 'available',
                'spark_ui_url': 'http://localhost:4040'
            })
        else:
            return jsonify({
                'status': 'unavailable',
                'spark_ui_url': None
            })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e),
            'spark_ui_url': None
        })


@app.route('/api/spark-stop', methods=['POST'])
def api_spark_stop():
    """Stop the background Spark session if it's running."""
    global analyzer_instance
    if not analyzer_instance:
        return jsonify({'status': 'not_running'})

    try:
        analyzer_instance.stop()
    except Exception as e:
        return jsonify({'status': 'error', 'error': str(e)}), 500

    analyzer_instance = None
    return jsonify({'status': 'stopped'})


@app.errorhandler(413)
def file_too_large(e):
    """Handle file too large error."""
    return jsonify({'error': 'File too large. Maximum size is 50MB'}), 413


@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors."""
    return jsonify({'error': 'Resource not found'}), 404


@app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors."""
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    print("=" * 60)
    print("SPOTIFY PLAYLIST ANALYZER - WEB SERVER")
    print("=" * 60)
    print(f"\nServer starting...")
    print(f"Upload folder: {UPLOAD_FOLDER}")
    print(f"PySpark analyzer: {'Available' if ANALYZER_AVAILABLE else 'Not available (using demo mode)'}")
    print(f"\nOpen your browser and navigate to:")
    print(f"   http://localhost:5000")
    print(f"\nPress Ctrl+C to stop the server\n")
    print("=" * 60 + "\n")
    
    # Try waitress first, fall back to Flask dev server
    try:
        from waitress import serve
        print("Starting Waitress WSGI server...")
        serve(app, host='0.0.0.0', port=5000, threads=4)
    except ImportError:
        print("Waitress not installed, using Flask development server...")
        app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
    except KeyboardInterrupt:
        print("\nServer stopped by user")
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
