import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

print("Testing Flask import...")
from flask import Flask
from flask_cors import CORS

print("Creating Flask app...")
app = Flask(__name__, static_folder='../frontend', template_folder='../frontend')
CORS(app)

@app.route('/')
def index():
    return "Hello World!"

@app.route('/api/health')
def health():
    return {"status": "ok"}

if __name__ == '__main__':
    print("\n" + "="*60)
    print("MINIMAL FLASK TEST SERVER")
    print("="*60)
    print("Starting on http://localhost:5000")
    print("="*60 + "\n")
    
    try:
        app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False, threaded=True)
    except KeyboardInterrupt:
        print("\nServer stopped")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
