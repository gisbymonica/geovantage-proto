# GeoSelect Local Development - Quick Start Guide

## 🚀 Get Started in 2 Minutes

### Option 1: Using Python Directly (Recommended)

```bash
# Navigate to the local dev server directory
cd local_dev_server

# Install dependencies
pip install -r requirements.txt

# Run the server
python app.py
```

Then open your browser to: **http://localhost:5000**

### Option 2: Using Python Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it (Windows)
venv\Scripts\activate

# Or on Mac/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the server
python app.py
```

### Option 3: Using Docker (if available)

```bash
docker build -t geoselect .
docker run -p 5000:5000 geoselect
```

## 📖 What's Included

This local development environment simulates a complete Smart Site Selection system **without AWS**:

### Features
✅ **Demographic Analysis** - Population, age groups, income distribution  
✅ **POI Search** - Find cafes, gyms, shopping centers nearby  
✅ **Property Listings** - Search for retail/office spaces  
✅ **Distance Calculation** - Haversine geodesic distance  
✅ **Cannibalization Detection** - Competitor proximity analysis  
✅ **Multi-Criteria Scoring** - Location suitability scoring  
✅ **SWOT Analysis** - Strategic analysis with Go/No-Go recommendations  
✅ **Natural Language Queries** - AI-like agent that understands retail queries  

### Coverage
📍 **5 UK Cities**: Bradford, Leeds, Sheffield, Manchester, London  
📊 **100+ Data Points**: Demographics, retailers, POIs, properties  
🎯 **Brand Vibes**: Luxury, Budget, Trendy, Traditional  

## 🎯 How to Use

### 1. Via Web UI (Easiest)
Visit **http://localhost:5000** and:
- Enter natural language queries like "Find luxury retail in London"
- Browse sample queries
- Try different tools
- View reasoning logs

### 2. Via API (For Developers)

```bash
# Query with natural language
curl -X POST http://localhost:5000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Find retail locations in Manchester with high demographics",
    "brand_vibe": "luxury"
  }'

# Get demographics of a location
curl -X POST http://localhost:5000/api/demographic/query \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 53.8008,
    "longitude": -1.5491
  }'

# Search for nearby POIs
curl -X POST http://localhost:5000/api/poi/search \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 53.8008,
    "longitude": -1.5491,
    "radius_m": 1000,
    "categories": ["cafe", "gym"]
  }'

# Detect cannibalization risks
curl -X POST http://localhost:5000/api/spatial/cannibalization \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 53.8008,
    "longitude": -1.5491,
    "distance_threshold_m": 1000
  }'

# Generate SWOT analysis
curl -X POST http://localhost:5000/api/swot/generate \
  -H "Content-Type: application/json" \
  -d '{
    "site_name": "My Retail Location",
    "latitude": 53.8008,
    "longitude": -1.5491
  }'
```

## 📊 API Endpoints

### Health & Info
- `GET /api/health` - System status
- `GET /api/info` - System information
- `GET /api/samples/locations` - Get sample UK cities
- `GET /api/samples/queries` - Get example queries

### Demographic Tool
- `POST /api/demographic/query` - Query demographics by coordinates
- `GET /api/demographic/h3/{h3_cell}` - Query by H3 cell

### POI Tool
- `POST /api/poi/search` - Search nearby POIs
- `GET /api/poi/categories` - Get available categories

### Property Search
- `POST /api/properties/search` - Search property listings

### Spatial Analysis
- `POST /api/spatial/distance` - Calculate distance
- `POST /api/spatial/isochrone` - Get travel-time polygon
- `POST /api/spatial/cannibalization` - Detect competitors

### Synthesis & Analysis
- `POST /api/synthesis/score` - Score location
- `POST /api/swot/generate` - Generate SWOT analysis
- `POST /api/query` - **Main endpoint** - Natural language query

## 🧪 Sample Queries to Try

```
1. "Find luxury retail locations in London with high foot traffic"
   → Multi-criteria analysis for luxury brands

2. "Where should I open a budget supermarket in Manchester?"
   → Demographic and accessibility analysis

3. "Analyze cannibalization risk for a new coffee shop near my existing cafe"
   → Competitor proximity analysis

4. "Find trending retail areas in UK cities with young demographics"
   → Demographic and trend filtering

5. "Score different locations in Leeds for a mid-range retail store"
   → Location scoring for mixed brands
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────┐
│         Web Browser (UI)                │
│      http://localhost:5000              │
└────────────┬────────────────────────────┘
             │
             ↓
┌─────────────────────────────────────────┐
│         Flask Web Server                │
│         (app.py, port 5000)             │
└────────────┬────────────────────────────┘
             │
    ┌────────┼────────┐
    ↓        ↓        ↓
┌──────┐ ┌──────┐ ┌──────────┐
│ Mock │ │ Mock │ │Bedrock   │
│ Data │ │Lambda│ │Agent     │
│ Gen  │ │Funcs │ │Mock      │
└──────┘ └──────┘ └──────────┘
    │        │        │
    └────────┼────────┘
             ↓
    ┌─────────────────┐
    │  In-Memory Data │
    │ (No AWS/DB!)    │
    └─────────────────┘
```

## 📁 File Structure

```
local_dev_server/
├── app.py                      # Main Flask server
├── mock_data_generator.py      # UK location data generator
├── mock_lambda_functions.py    # Tool implementations
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## 🔍 Example Workflow

1. User enters: *"Find luxury retail in Leeds"*
2. Bedrock Agent Mock:
   - **REASONING**: Detects intent = LOCATION_SCORING
   - **ACTING**: Calls DemographicTool, POITool, SpatialSynthesizer
   - **REFLECTION**: Generates insights and recommendations
3. System returns:
   - Location scores (demographics, POIs, street presence)
   - SWOT analysis
   - Go/No-Go recommendation
   - Reasoning/decision log

## 🛠️ Development Tips

### Add New Data
Edit `mock_data_generator.py`:
```python
def get_sample_locations(self):
    # Add your locations here
```

### Modify Scoring Logic
Edit `mock_lambda_functions.py` in `SpatialSynthesizerMock.score_location()`

### Change Default Thresholds
Edit `local_dev_server/app.py` to adjust defaults

### Extend with New Tools
1. Create new class in `mock_lambda_functions.py`
2. Add endpoint in `app.py`
3. Wire into BedrockAgentMock

## 🧪 Testing

### Check System Health
```bash
curl http://localhost:5000/api/health
```

### Test All Endpoints
Visit http://localhost:5000/api/info for full list

### Run Sample Query
```bash
curl -X POST http://localhost:5000/api/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Find luxury retail in London", "brand_vibe": "luxury"}'
```

## ⚡ Performance

- **Full query processing**: < 1 second
- **All data**: Loaded in memory (100+ points)
- **CPU impact**: Minimal
- **Memory footprint**: < 100 MB

## 📚 Next Steps

After testing locally:

1. **Deploy to AWS**
   - Use actual RDS PostGIS for data
   - Deploy Lambda functions
   - Set up Bedrock Agent
   - Configure API Gateway

2. **Production Data**
   - Load UK Census data
   - Import Overture Maps POIs
   - Real property listings integration

3. **Advanced Features**
   - Real-time transit data
   - Machine learning scoring
   - Redis caching layer
   - Web UI improvements

## ❓ Troubleshooting

### Port 5000 Already in Use
```bash
# Try different port
python app.py --port=5001

# Or kill existing process
lsof -ti:5000 | xargs kill -9  # Mac/Linux
netstat -ano | findstr ":5000" # Windows (show PID)
taskkill /PID <PID> /F         # Windows (kill)
```

### Import Errors
```bash
# Ensure you're in local_dev_server directory
cd local_dev_server

# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

### Flask Not Starting
```bash
# Check Python version (needs 3.7+)
python --version

# Check Flask installation
pip show flask

# Try verbose mode
python -u app.py
```

## 📞 Support

For issues or questions about the local development setup, check the main project documentation in `/docs`.

## 📄 License

This is part of the GeoSelect Smart Site Selection Geo-Agent project.

---

**Happy Analyzing!** 🌍✨

