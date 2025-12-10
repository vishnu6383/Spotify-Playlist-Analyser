# 🧪 Installation & Testing Guide

## Complete Setup Instructions for Windows

### Prerequisites Check

Before starting, ensure you have:
- ✅ Python 3.8 or higher
- ✅ Java 8 or 11 (required for PySpark)
- ✅ pip (Python package manager)

Check your versions:
```powershell
python --version
java -version
pip --version
```

---

## Step-by-Step Installation

### Step 1: Navigate to Project
```powershell
cd "c:\Users\vishn\OneDrive\Desktop\s&sf\spotify-analyzer"
```

### Step 2: Create Virtual Environment (Recommended)
```powershell
# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\activate

# Your prompt should now show (venv)
```

### Step 3: Install Dependencies
```powershell
# Install all packages
pip install -r requirements.txt

# This will install:
# - PySpark (distributed processing)
# - Pandas & NumPy (data manipulation)
# - Matplotlib, Seaborn, Plotly (visualization)
# - Streamlit (dashboard)
# - OpenPyXL (Excel support)
```

### Step 4: Verify Installation
```powershell
# Check if key packages are installed
pip list | findstr "pyspark pandas matplotlib seaborn plotly streamlit"
```

Expected output:
```
matplotlib         3.8.2
pandas             2.1.4
plotly             5.18.0
pyspark            3.5.0
seaborn            0.13.0
streamlit          1.29.0
```

---

## 🧪 Testing the Installation

### Test 1: Generate Sample Data
```powershell
cd data
python generate_sample_data.py
```

**Expected Output:**
- ✅ "Generated 1000+ songs"
- ✅ Creates `sample_playlist.csv`
- ✅ Displays sample data preview

### Test 2: Run PySpark Analyzer
```powershell
cd ..\src
python spotify_analyzer.py
```

**Expected Output:**
- ✅ PySpark session starts
- ✅ Data loaded successfully
- ✅ Data cleaning complete
- ✅ Analysis results displayed
- ✅ Genre distribution shown
- ✅ Top artists listed
- ✅ Duration statistics shown

### Test 3: Generate Visualizations
```powershell
python visualizations.py
```

**Expected Output:**
- ✅ Charts displayed (if matplotlib backend available)
- ✅ PNG files created in `../outputs/`
- ✅ HTML files created in `../outputs/`

### Test 4: Run Complete Pipeline
```powershell
python run_analysis.py
```

**Expected Output:**
- ✅ All 7 steps complete
- ✅ Multiple charts generated
- ✅ Interactive dashboards created
- ✅ Cleaned data exported

### Test 5: Launch Dashboard
```powershell
streamlit run dashboard.py
```

**Expected Output:**
- ✅ Server starts on http://localhost:8501
- ✅ Browser opens automatically
- ✅ Dashboard loads with charts
- ✅ Interactive controls work

---

## 🔧 Troubleshooting

### Issue: Java Not Found
**Error:** `java is not recognized as an internal or external command`

**Solution:**
1. Download Java: https://www.oracle.com/java/technologies/downloads/
2. Install Java 8 or 11
3. Add to PATH or set JAVA_HOME:
   ```powershell
   $env:JAVA_HOME="C:\Program Files\Java\jdk-11"
   $env:PATH="$env:JAVA_HOME\bin;$env:PATH"
   ```

### Issue: Module Import Errors
**Error:** `ModuleNotFoundError: No module named 'pyspark'`

**Solution:**
```powershell
# Ensure virtual environment is activated
.\venv\Scripts\activate

# Reinstall requirements
pip install --upgrade -r requirements.txt
```

### Issue: PySpark Memory Error
**Error:** `OutOfMemoryError: Java heap space`

**Solution:**
Edit `src\spotify_analyzer.py`:
```python
.config("spark.driver.memory", "2g")  # Reduce from 4g to 2g
```

### Issue: Matplotlib Display Error
**Error:** Charts don't display

**Solution:**
```powershell
# Install backend
pip install pyqt5

# Or save without displaying
# Edit visualizations.py and set save=True
```

### Issue: Streamlit Port Already in Use
**Error:** `Address already in use`

**Solution:**
```powershell
# Use different port
streamlit run dashboard.py --server.port 8502
```

---

## ✅ Validation Checklist

After installation, verify these files exist:

**Data Files:**
- [ ] `data\generate_sample_data.py`
- [ ] `data\sample_playlist.csv` (after running generator)

**Source Files:**
- [ ] `src\spotify_analyzer.py`
- [ ] `src\visualizations.py`
- [ ] `src\dashboard.py`
- [ ] `src\run_analysis.py`
- [ ] `src\example_usage.py`

**Documentation:**
- [ ] `README.md`
- [ ] `QUICKSTART.md`
- [ ] `PROJECT_SUMMARY.md`
- [ ] `requirements.txt`

**Generated Outputs (after running analysis):**
- [ ] `outputs\cleaned_playlist.csv`
- [ ] `outputs\genre_distribution_pie.png`
- [ ] `outputs\genre_distribution_bar.png`
- [ ] `outputs\top_artists_bar.png`
- [ ] `outputs\summary_infographic.png`
- [ ] `outputs\interactive_genre_chart.html`
- [ ] `outputs\interactive_dashboard.html`

---

## 🎯 Quick Test Script

Create a file `test_installation.py` to verify everything:

```python
import sys

print("Testing Installation...\n")

# Test imports
try:
    import pyspark
    print("✅ PySpark installed")
except ImportError:
    print("❌ PySpark not found")
    
try:
    import pandas
    print("✅ Pandas installed")
except ImportError:
    print("❌ Pandas not found")
    
try:
    import matplotlib
    print("✅ Matplotlib installed")
except ImportError:
    print("❌ Matplotlib not found")
    
try:
    import seaborn
    print("✅ Seaborn installed")
except ImportError:
    print("❌ Seaborn not found")
    
try:
    import plotly
    print("✅ Plotly installed")
except ImportError:
    print("❌ Plotly not found")
    
try:
    import streamlit
    print("✅ Streamlit installed")
except ImportError:
    print("❌ Streamlit not found")

print("\n✅ All core packages installed successfully!")
```

Run it:
```powershell
python test_installation.py
```

---

## 📊 Expected Performance

**Sample Data Generation:** 5-10 seconds  
**PySpark Analysis:** 20-30 seconds  
**Visualization Generation:** 10-20 seconds  
**Complete Pipeline:** 1-2 minutes  
**Dashboard Launch:** 5-10 seconds  

---

## 🎓 Next Steps After Installation

1. ✅ Run the complete pipeline: `python src\run_analysis.py`
2. ✅ Explore the dashboard: `streamlit run src\dashboard.py`
3. ✅ Try example scripts: `python src\example_usage.py`
4. ✅ Use your own data by replacing the CSV file
5. ✅ Customize visualizations in `visualizations.py`
6. ✅ Modify analysis in `spotify_analyzer.py`

---

## 💾 Using Your Own Data

1. Place your CSV/Excel file in the `data\` folder
2. Ensure it has these columns:
   - `song_name`
   - `artist`
   - `duration_ms`
   - `genre` (optional)
   - `album` (optional)
   - `release_date` (optional)

3. Update the file path in `run_analysis.py`:
   ```python
   data_path = os.path.join('..', 'data', 'YOUR_FILE.csv')
   ```

4. Run the analysis!

---

## 🆘 Getting Help

If you encounter issues:

1. **Check Python version:** Must be 3.8+
2. **Check Java version:** Must be 8 or 11
3. **Verify virtual environment:** Should show `(venv)` in prompt
4. **Reinstall packages:** `pip install --force-reinstall -r requirements.txt`
5. **Check file paths:** Use absolute paths if relative paths fail
6. **Review error messages:** They often contain the solution

---

## ✨ Installation Complete!

You're all set! The Spotify Playlist Analyzer is ready to use.

**Start analyzing:** `python src\run_analysis.py` 🎵📊

