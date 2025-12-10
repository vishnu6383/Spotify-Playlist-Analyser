# Large Spotify Dataset - README

## Dataset Overview

**File**: `large_spotify_dataset.csv`  
**Size**: 500 rows × 30 columns  
**Format**: CSV (Comma-Separated Values)  
**Total Duration**: 34.59 hours of music  
**Created**: November 29, 2025

---

## Dataset Contents

### Statistics
- **Total Songs**: 500
- **Unique Artists**: 100 (from pop stars to classical composers)
- **Unique Genres**: 20 (pop, rock, hip hop, jazz, classical, etc.)
- **Unique Albums**: 100
- **Date Range**: 2020-2024 (5 years of releases)
- **Listening Period**: Jan 2023 - Nov 2024 (~2 years)
- **Average Song Duration**: 4.15 minutes
- **Average Popularity**: 48.6/100
- **Explicit Content**: 26.6%

---

## Column Descriptions (30 Total)

### 1. Basic Track Information
| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `song_name` | String | Song title with artist | "Taylor Swift - Track 1" |
| `artist` | String | Artist/band name | "Taylor Swift" |
| `album` | String | Album name | "Midnights" |
| `genre` | String | Music genre | "pop", "rock", "jazz" |

### 2. Audio Features (Spotify-like metrics)
| Column | Type | Range | Description |
|--------|------|-------|-------------|
| `duration_ms` | Integer | 120000-360000 | Song length in milliseconds (2-6 min) |
| `duration_minutes` | Float | 2.0-6.0 | Song length in minutes |
| `tempo` | Float | 60-180 | Beats per minute (BPM) |
| `key` | String | C, C#, D, ... B | Musical key |
| `mode` | String | Major/Minor | Musical mode |
| `time_signature` | Integer | 3, 4, 5, 6 | Time signature (beats per measure) |
| `acousticness` | Float | 0-1 | Confidence measure of acoustic sound |
| `danceability` | Float | 0-1 | How suitable for dancing |
| `energy` | Float | 0-1 | Intensity and activity measure |
| `instrumentalness` | Float | 0-0.5 | Predicts if track has no vocals |
| `liveness` | Float | 0-0.4 | Presence of audience in recording |
| `loudness` | Float | -20 to 0 | Overall loudness in decibels |
| `speechiness` | Float | 0-0.5 | Presence of spoken words |
| `valence` | Float | 0-1 | Musical positiveness/happiness |

### 3. Metadata
| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `release_date` | Date | When song was released | "2023-05-15" |
| `year` | Integer | Release year | 2023 |
| `popularity` | Integer | Popularity score 0-100 | 85 |
| `explicit` | Boolean | Contains explicit content | True/False |
| `language` | String | Song language | "English", "Spanish", "Korean" |
| `mood` | String | Song mood/vibe | "Happy", "Energetic", "Calm" |

### 4. Listening Data
| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `listened_at` | Timestamp | When user listened | "2024-03-15 14:30:00" |
| `listen_hour` | Integer | Hour of day (0-23) | 14 |
| `listen_day_of_week` | String | Day name | "Monday", "Friday" |
| `listen_month` | String | Month name | "January", "December" |
| `play_count` | Integer | Number of times played | 1-50 |
| `liked` | Boolean | User liked the song | True/False |

---

## Visualizations This Dataset Enables

### 📊 1. Genre Distribution
- **Pie Chart**: Percentage breakdown by genre
- **Bar Chart**: Song count per genre
- **Data**: 20 unique genres (pop, rock, hip hop, r&b, electronic, indie, jazz, classical, country, reggae, k-pop, latin, alternative, folk, blues, soul, funk, disco, metal, punk)

### 🎤 2. Top Artists Analysis
- **Horizontal Bar Chart**: Top 10/20 artists by song count
- **Data**: 100 unique artists across all genres
- **Range**: 1-15 songs per artist

### ⏰ 3. Hourly Listening Pattern
- **Line Chart**: Songs played each hour (0-23)
- **Insights**: Peak listening hours, quiet periods
- **Data**: Full 24-hour coverage

### 📅 4. Monthly Trends
- **Line/Area Chart**: Listening activity per month
- **Data**: 12 months coverage (Jan-Dec)
- **Insights**: Seasonal preferences

### 📆 5. Day of Week Analysis
- **Bar Chart**: Which days you listen most
- **Data**: Monday through Sunday
- **Insights**: Weekday vs weekend patterns

### 🎭 6. Mood Distribution
- **Pie/Donut Chart**: Emotional tone of playlist
- **Data**: 10 moods (Happy, Sad, Energetic, Calm, Romantic, Angry, Nostalgic, Motivational, Chill, Upbeat)

### 🎵 7. Audio Features Analysis
Multiple visualizations:
- **Energy vs Danceability** (Scatter plot)
- **Tempo Distribution** (Histogram)
- **Valence (Happiness) trend** (Line chart)
- **Loudness comparison** (Box plot)
- **Acousticness by genre** (Grouped bar)

### 📈 8. Temporal Trends
- **Release Year Distribution**: Songs by release year (2020-2024)
- **Listening Timeline**: Play frequency over time
- **Peak Activity Months**: Busiest listening periods

### 🌍 9. Language Distribution
- **Pie Chart**: Songs by language
- **Data**: 8 languages (English, Spanish, Korean, French, Japanese, Portuguese, German, Italian)

### ⏱️ 10. Duration Analysis
- **Histogram**: Song length distribution
- **Box Plot**: Duration by genre
- **Stats**: Average, min, max duration
- **Range**: 2-6 minutes per song

### 🎹 11. Musical Key Analysis
- **Circular Chart**: Distribution across 12 keys
- **Bar Chart**: Major vs Minor modes
- **Data**: All 12 chromatic keys

### 💯 12. Popularity Metrics
- **Scatter Plot**: Popularity vs play count
- **Histogram**: Popularity distribution
- **Heatmap**: Genre vs popularity
- **Average**: 48.6/100

---

## Sample Use Cases

### Use Case 1: Genre Preference Analysis
**Question**: What are my top 3 genres?
**Visualization**: Pie chart with top 3 highlighted
**Data Used**: `genre` column grouped and counted

### Use Case 2: Listening Habits
**Question**: When do I listen to music most?
**Visualization**: Line chart with hourly pattern
**Data Used**: `listen_hour` column aggregated

### Use Case 3: Energy Level Tracking
**Question**: Do I prefer high-energy or calm music?
**Visualization**: Distribution chart of `energy` values
**Data Used**: `energy` column (0-1 scale)

### Use Case 4: Artist Loyalty
**Question**: Which artist do I listen to most?
**Visualization**: Horizontal bar chart, top 10 artists
**Data Used**: `artist` column with counts

### Use Case 5: Mood Analysis
**Question**: What's my emotional playlist profile?
**Visualization**: Donut chart with mood segments
**Data Used**: `mood` column distribution

---

## Data Quality

### Features
✅ **No Missing Values**: All 30 columns fully populated  
✅ **Realistic Ranges**: All numeric values within expected bounds  
✅ **Diverse Content**: 100 artists, 20 genres, 100 albums  
✅ **Temporal Coverage**: 2 years of listening history  
✅ **Rich Metadata**: 30 different attributes per song  

### Data Integrity
- All timestamps are valid and sequential
- Audio features follow Spotify API ranges (0-1 for most)
- Popularity scores realistic (0-100)
- Duration values reasonable (2-6 minutes)
- Explicit content ~25% (realistic proportion)

---

## How to Use

### Step 1: Locate File
```
C:\Users\vishn\OneDrive\Desktop\s&sf\spotify-analyzer\large_spotify_dataset.csv
```

### Step 2: Upload to Application
1. Open http://localhost:5000
2. Go to "Upload" section
3. Drag & drop `large_spotify_dataset.csv` OR click "Choose File"
4. Click "Analyze Playlist"

### Step 3: Wait for Analysis
- Progress bar will show: 20% → 40% → 60% → 80% → 100%
- Processing time: ~5-10 seconds for 500 rows

### Step 4: View Results
Dashboard will display:
- Summary statistics cards
- Interactive charts
- Smart insights
- Export options

---

## Expected Analysis Results

### Summary Statistics
```
Total Songs: 500
Unique Artists: 100
Albums: 100
Genres: 20
Avg Duration: 4.15 minutes
Total Hours: 34.59 hours
```

### Top Genres (Approximate)
The dataset is balanced, but expect these to be prominent:
- Pop (50-70 songs)
- Rock (40-60 songs)
- Hip Hop (40-60 songs)
- Electronic (30-50 songs)
- R&B (30-50 songs)

### Top Artists (Sample)
Artists with most songs (~8-15 songs each):
- Taylor Swift
- The Weeknd
- Drake
- Ed Sheeran
- Billie Eilish

### Listening Patterns
- **Peak Hours**: 14:00-20:00 (afternoon/evening)
- **Busy Days**: Friday, Saturday
- **Active Months**: Summer months (Jun-Aug)

---

## Technical Details

### File Format
- **Encoding**: UTF-8
- **Delimiter**: Comma (,)
- **Line Ending**: CRLF (Windows)
- **Header**: Yes (first row contains column names)
- **Quoting**: Minimal (only when necessary)

### Data Types
```python
song_name           object (string)
artist              object (string)
album               object (string)
genre               object (string)
duration_ms         int64
tempo               float64
key                 object (string)
mode                object (string)
time_signature      int64
acousticness        float64
danceability        float64
energy              float64
instrumentalness    float64
liveness            float64
loudness            float64
speechiness         float64
valence             float64
release_date        object (date string)
popularity          int64
explicit            bool
language            object (string)
listened_at         object (timestamp string)
play_count          int64
liked               bool
mood                object (string)
year                int64
duration_minutes    float64
listen_hour         int64
listen_day_of_week  object (string)
listen_month        object (string)
```

### File Size
- **Rows**: 500
- **Columns**: 30
- **Approximate Size**: ~150-200 KB
- **Memory Usage**: ~120 KB when loaded

---

## Comparison with Real Spotify Data

### Similarities ✅
- Audio feature ranges match Spotify API
- Popularity scoring (0-100 scale)
- Duration patterns realistic
- Genre diversity
- Explicit content proportion

### Differences ⚠️
- This is **simulated data** for testing
- Real Spotify includes:
  - ISRC codes
  - Spotify track URIs
  - Album cover URLs
  - Artist IDs
  - More precise audio analysis
  
### Purpose
This dataset is designed for:
✅ **Testing** the application with realistic data  
✅ **Demonstrating** visualization capabilities  
✅ **Learning** data analysis with PySpark  
❌ **NOT** for production Spotify API integration  

---

## Additional Files

Two datasets available:

### 1. `large_spotify_dataset.csv` (THIS FILE)
- **Size**: 500 rows × 30 columns
- **Purpose**: Comprehensive testing
- **Best for**: Full feature demonstration

### 2. `test_upload.csv`
- **Size**: 20 rows × 9 columns
- **Purpose**: Quick testing
- **Best for**: Rapid validation

---

## Troubleshooting

### Issue: File Won't Upload
**Solution**: 
- Check file size (<100MB)
- Verify CSV format
- Try opening in Excel to verify integrity

### Issue: Some Columns Not Visualized
**Reason**: 
- Application focuses on key columns: artist, genre, duration, listened_at
- Advanced features (tempo, valence, etc.) available for future visualizations

### Issue: Analysis Takes Long
**Normal Behavior**:
- 500 rows should process in 5-10 seconds
- PySpark initialization adds 2-3 seconds
- If >30 seconds, check backend logs

---

## Future Enhancements

This dataset supports these planned features:

### Phase 1
- [ ] Audio feature scatter plots
- [ ] Mood-based filtering
- [ ] Language analysis charts
- [ ] Day of week heatmap

### Phase 2
- [ ] Correlation analysis (energy vs danceability)
- [ ] Clustering songs by audio features
- [ ] Recommendation engine
- [ ] Playlist optimization

### Phase 3
- [ ] Machine learning predictions
- [ ] Mood detection models
- [ ] Tempo-based workout playlists
- [ ] Genre classifier training

---

## Credits

**Generated by**: generate_large_dataset.py  
**Framework**: Python + Pandas  
**Date**: November 29, 2025  
**Version**: 1.0  

**Data Sources** (simulated):
- Artist names: Mix of real popular artists
- Genres: Industry-standard categories
- Audio features: Spotify API-compatible ranges
- Listening patterns: Realistic user behavior

---

## License

This dataset is provided for **testing and educational purposes only**.  
- ✅ Free to use for development
- ✅ Free to modify
- ✅ Free to share
- ❌ Not for commercial use
- ❌ Not real Spotify data

---

## Quick Reference

### File Location
```
C:\Users\vishn\OneDrive\Desktop\s&sf\spotify-analyzer\large_spotify_dataset.csv
```

### Upload URL
```
http://localhost:5000
```

### Expected Processing Time
```
5-10 seconds for 500 rows
```

### Key Columns for Visualization
```
artist, genre, duration_ms, listened_at, popularity, mood
```

---

**Ready to analyze!** 🎵 📊 🚀

Upload this file to your Spotify Playlist Analyzer and explore your music data!
