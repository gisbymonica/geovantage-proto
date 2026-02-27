#!/usr/bin/env python3
"""
GeoSelect Local Development Server

A complete local implementation of the Smart Site Selection Geo-Agent system.
This server mocks all AWS services, Lambda functions, and RDS/PostGIS for local development.

Run: python app.py
    Then navigate to http://localhost:5000
"""

import json
import os
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple
import random
import math

# Flask imports
from flask import Flask, jsonify, request, send_from_directory, render_template_string
from flask_cors import CORS

# Local imports
sys.path.insert(0, os.path.dirname(__file__))
from mock_data_generator import MockDataGenerator
from mock_lambda_functions import (
    DemographicToolMock,
    POIToolMock,
    SearchToolMock,
    SpatialAnalysisToolMock,
    SpatialSynthesizerMock,
    SWOTAnalyzerMock,
    BedrockAgentMock
)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize mock data generator
data_gen = MockDataGenerator()

# Initialize mock services
demographic_tool = DemographicToolMock(data_gen)
poi_tool = POIToolMock(data_gen)
search_tool = SearchToolMock(data_gen)
spatial_tool = SpatialAnalysisToolMock()
synthesizer = SpatialSynthesizerMock(data_gen)
swot_analyzer = SWOTAnalyzerMock()
bedrock_agent = BedrockAgentMock(
    demographic_tool=demographic_tool,
    poi_tool=poi_tool,
    search_tool=search_tool,
    spatial_tool=spatial_tool,
    synthesizer=synthesizer,
    swot_analyzer=swot_analyzer
)


# ============================================================================
# HEALTH AND STATUS ENDPOINTS
# ============================================================================

@app.route('/api/health', methods=['GET'])
def health():
    """System health check"""
    return jsonify({
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0-local",
        "mode": "local-development",
        "services": {
            "demographic_tool": "ready",
            "poi_tool": "ready",
            "search_tool": "ready",
            "spatial_analysis_tool": "ready",
            "spatial_synthesizer": "ready",
            "swot_analyzer": "ready",
            "bedrock_agent": "ready"
        }
    }), 200


@app.route('/api/info', methods=['GET'])
def info():
    """Get system information"""
    return jsonify({
        "system": "GeoSelect - Smart Site Selection Geo-Agent",
        "mode": "LOCAL DEVELOPMENT (NO AWS)",
        "timestamp": datetime.utcnow().isoformat(),
        "capabilities": [
            "Demographic analysis",
            "POI proximity search",
            "Property search and filtering",
            "Distance and spatial calculations",
            "Cannibalization detection",
            "Multi-criteria site synthesis",
            "SWOT analysis generation",
            "Natural language query processing"
        ],
        "data_coverage": {
            "uk_locations": "Bradford, Leeds, Sheffield, Manchester, London (UK major cities)",
            "demographics": "Population, age distribution, income levels (mock data)",
            "pois": "Retail stores, cafes, gyms, shopping centers (mock data)",
            "properties": "Commercial property listings (mock data)"
        },
        "documentation": "Visit http://localhost:5000 for the web UI"
    }), 200


# ============================================================================
# DEMOGRAPHIC TOOL ENDPOINTS
# ============================================================================

@app.route('/api/demographic/query', methods=['POST'])
def demographic_query():
    """Query demographic data for a location"""
    try:
        data = request.json
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        h3_resolution = data.get('h3_resolution', 9)
        
        if latitude is None or longitude is None:
            return jsonify({"error": "Missing latitude or longitude"}), 400
        
        result = demographic_tool.query_demographics(
            latitude=latitude,
            longitude=longitude,
            h3_resolution=h3_resolution
        )
        
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/demographic/h3/<h3_cell>', methods=['GET'])
def demographic_by_h3(h3_cell):
    """Get demographic data for an H3 cell"""
    try:
        result = demographic_tool.query_by_h3_cell(h3_cell)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================================
# POI TOOL ENDPOINTS
# ============================================================================

@app.route('/api/poi/search', methods=['POST'])
def poi_search():
    """Search for POIs near a location"""
    try:
        data = request.json
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        radius_m = data.get('radius_m', 1000)
        categories = data.get('categories', ['all'])
        
        if latitude is None or longitude is None:
            return jsonify({"error": "Missing latitude or longitude"}), 400
        
        result = poi_tool.search_pois(
            latitude=latitude,
            longitude=longitude,
            radius_m=radius_m,
            categories=categories
        )
        
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/poi/categories', methods=['GET'])
def poi_categories():
    """Get available POI categories"""
    categories = poi_tool.get_categories()
    return jsonify({"categories": categories}), 200


# ============================================================================
# PROPERTY SEARCH ENDPOINTS
# ============================================================================

@app.route('/api/properties/search', methods=['POST'])
def property_search():
    """Search for properties"""
    try:
        data = request.json
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        radius_m = data.get('radius_m', 5000)
        min_price = data.get('min_price')
        max_price = data.get('max_price')
        property_type = data.get('property_type')
        
        result = search_tool.search_properties(
            latitude=latitude,
            longitude=longitude,
            radius_m=radius_m,
            min_price=min_price,
            max_price=max_price,
            property_type=property_type
        )
        
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================================
# SPATIAL ANALYSIS ENDPOINTS
# ============================================================================

@app.route('/api/spatial/distance', methods=['POST'])
def spatial_distance():
    """Calculate distance between two points"""
    try:
        data = request.json
        point1 = data.get('point1')  # [lat, lon]
        point2 = data.get('point2')  # [lat, lon]
        
        result = spatial_tool.calculate_distance(point1, point2)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/spatial/isochrone', methods=['POST'])
def spatial_isochrone():
    """Calculate isochrone (travel-time catchment area)"""
    try:
        data = request.json
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        travel_mode = data.get('travel_mode', 'walk')  # 'walk' or 'drive'
        duration_minutes = data.get('duration_minutes', 10)
        
        result = spatial_tool.calculate_isochrone(
            latitude=latitude,
            longitude=longitude,
            travel_mode=travel_mode,
            duration_minutes=duration_minutes
        )
        
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/spatial/cannibalization', methods=['POST'])
def spatial_cannibalization():
    """Detect cannibalization risks"""
    try:
        data = request.json
        candidate_lat = data.get('latitude')
        candidate_lon = data.get('longitude')
        distance_threshold = data.get('distance_threshold_m', 1000)
        
        result = spatial_tool.detect_cannibalization(
            latitude=candidate_lat,
            longitude=candidate_lon,
            distance_threshold=distance_threshold
        )
        
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================================
# SYNTHESIS AND ANALYSIS ENDPOINTS
# ============================================================================

@app.route('/api/synthesis/score', methods=['POST'])
def synthesis_score():
    """Score locations by multi-criteria analysis"""
    try:
        data = request.json
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        brand_vibe = data.get('brand_vibe', 'mixed')
        criteria = data.get('criteria', ['demographics', 'poi', 'foot_traffic'])
        
        result = synthesizer.score_location(
            latitude=latitude,
            longitude=longitude,
            brand_vibe=brand_vibe,
            criteria=criteria
        )
        
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/swot/generate', methods=['POST'])
def generate_swot():
    """Generate SWOT analysis for a site"""
    try:
        data = request.json
        site_name = data.get('site_name', 'Candidate Site')
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        
        result = swot_analyzer.generate_swot(
            site_name=site_name,
            latitude=latitude,
            longitude=longitude
        )
        
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================================
# BEDROCK AGENT ENDPOINTS (Main Query Interface)
# ============================================================================

@app.route('/api/query', methods=['POST'])
def bedrock_query():
    """Main natural language query endpoint - uses Bedrock Agent mock"""
    try:
        data = request.json
        query = data.get('query')
        brand_vibe = data.get('brand_vibe', 'mixed')
        
        if not query:
            return jsonify({"error": "Missing query"}), 400
        
        result = bedrock_agent.process_query(
            query=query,
            brand_vibe=brand_vibe
        )
        
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================================
# SAMPLE DATA ENDPOINTS
# ============================================================================

@app.route('/api/samples/locations', methods=['GET'])
def sample_locations():
    """Get sample locations for testing"""
    locations = data_gen.get_sample_locations()
    return jsonify({"locations": locations}), 200


@app.route('/api/samples/queries', methods=['GET'])
def sample_queries():
    """Get sample queries to try"""
    queries = [
        {
            "query": "Find luxury retail locations in London with high foot traffic",
            "description": "Multi-criteria search for luxury brand",
            "brand_vibe": "luxury"
        },
        {
            "query": "Where should I open a budget supermarket in Manchester?",
            "description": "Budget-friendly location analysis",
            "brand_vibe": "budget"
        },
        {
            "query": "Analyze cannibalization risk for a new coffee shop near my existing cafe",
            "description": "Competitor proximity analysis",
            "params": {"distance_threshold_m": 500}
        },
        {
            "query": "Find trending retail areas in UK cities with young demographics",
            "description": "Demographic and trend-based search",
            "brand_vibe": "trendy"
        },
        {
            "query": "Score different locations in Leeds for a mid-range retail store",
            "description": "Multi-location comparison",
            "brand_vibe": "mixed"
        }
    ]
    return jsonify({"sample_queries": queries}), 200


# ============================================================================
# WEB UI
# ============================================================================

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GeoSelect - Smart Site Selection</title>
    <!-- Leaflet.js for maps -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css" />
    <script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
        }

        header {
            background: white;
            border-radius: 10px;
            padding: 30px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }

        h1 {
            color: #333;
            margin-bottom: 10px;
            font-size: 2em;
        }

        .subtitle {
            color: #666;
            font-size: 1.1em;
        }

        .mode-badge {
            display: inline-block;
            background: #4CAF50;
            color: white;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.9em;
            margin-top: 10px;
        }

        .main-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-bottom: 20px;
        }

        .card {
            background: white;
            border-radius: 10px;
            padding: 25px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }

        .query-section {
            grid-column: 1 / -1;
        }

        h2 {
            color: #333;
            margin-bottom: 20px;
            font-size: 1.5em;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }

        .form-group {
            margin-bottom: 15px;
        }

        label {
            display: block;
            margin-bottom: 5px;
            color: #333;
            font-weight: 500;
        }

        input, textarea, select {
            width: 100%;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 1em;
            font-family: inherit;
        }

        textarea {
            resize: vertical;
            min-height: 100px;
        }

        button {
            background: #667eea;
            color: white;
            border: none;
            padding: 12px 30px;
            border-radius: 5px;
            font-size: 1em;
            cursor: pointer;
            transition: background 0.3s;
        }

        button:hover {
            background: #764ba2;
        }

        button:disabled {
            background: #ccc;
            cursor: not-allowed;
        }

        .results {
            margin-top: 20px;
            padding: 15px;
            background: #f5f5f5;
            border-radius: 5px;
            max-height: 400px;
            overflow-y: auto;
        }

        .result-item {
            background: white;
            padding: 15px;
            margin-bottom: 10px;
            border-left: 4px solid #667eea;
            border-radius: 3px;
        }

        .result-title {
            font-weight: 600;
            color: #333;
            margin-bottom: 5px;
        }

        .result-value {
            color: #666;
            font-size: 0.95em;
        }

        .loading {
            text-align: center;
            color: #666;
            font-style: italic;
        }

        .error {
            background: #ffebee;
            border-left-color: #f44336 !important;
            color: #c62828;
        }

        .success {
            background: #e8f5e9;
            border-left-color: #4CAF50 !important;
            color: #2e7d32;
        }

        .instructions {
            background: #e3f2fd;
            border-left: 4px solid #2196F3;
            padding: 15px;
            border-radius: 3px;
            margin-bottom: 20px;
            color: #1565c0;
        }

        .stats {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 15px;
            margin-bottom: 20px;
        }

        .stat-box {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
        }

        .stat-number {
            font-size: 2em;
            font-weight: bold;
            margin-bottom: 5px;
        }

        .stat-label {
            font-size: 0.9em;
            opacity: 0.9;
        }

        .tabs {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
            border-bottom: 2px solid #ddd;
        }

        .tab {
            padding: 10px 20px;
            background: none;
            border: none;
            cursor: pointer;
            font-size: 1em;
            color: #666;
            border-bottom: 2px solid transparent;
            transition: all 0.3s;
        }

        .tab.active {
            color: #667eea;
            border-bottom-color: #667eea;
        }

        .tab-content {
            display: none;
        }

        .tab-content.active {
            display: block;
        }

        .sample-query {
            background: #f5f5f5;
            padding: 10px;
            margin: 5px 0;
            border-radius: 5px;
            cursor: pointer;
            border-left: 3px solid #667eea;
            transition: all 0.2s;
        }

        .sample-query:hover {
            background: #efefef;
            transform: translateX(5px);
        }

        #map {
            width: 100%;
            height: 400px;
            border-radius: 5px;
            margin: 20px 0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }

        .map-section {
            grid-column: 1 / -1;
        }

        .swot-container {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 15px;
            margin: 20px 0;
        }

        .swot-box {
            padding: 15px;
            border-radius: 5px;
            background: white;
            border-left: 4px solid;
        }

        .swot-strengths {
            border-left-color: #4CAF50;
            background: #f1f8f4;
        }

        .swot-weaknesses {
            border-left-color: #f44336;
            background: #ffebee;
        }

        .swot-opportunities {
            border-left-color: #2196F3;
            background: #e3f2fd;
        }

        .swot-threats {
            border-left-color: #ff9800;
            background: #fff3e0;
        }

        .swot-title {
            font-weight: 600;
            font-size: 1.1em;
            margin-bottom: 10px;
        }

        .swot-list {
            list-style: none;
            padding: 0;
        }

        .swot-list li {
            padding: 5px 0;
            font-size: 0.95em;
            color: #333;
        }

        .swot-list li:before {
            content: "✓ ";
            font-weight: bold;
            margin-right: 5px;
        }

        .recommendation-box {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 5px;
            margin: 15px 0;
            font-size: 1.1em;
            font-weight: 600;
        }

        footer {
            text-align: center;
            color: white;
            margin-top: 40px;
            padding: 20px;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🌍 GeoSelect</h1>
            <p class="subtitle">Smart Site Selection Geo-Agent</p>
            <div class="mode-badge">✓ Local Development Mode</div>
        </header>

        <div class="stats" id="stats">
            <div class="stat-box">
                <div class="stat-number">0</div>
                <div class="stat-label">Queries Processed</div>
            </div>
            <div class="stat-box">
                <div class="stat-number">5</div>
                <div class="stat-label">UK Cities Covered</div>
            </div>
            <div class="stat-box">
                <div class="stat-number">100+</div>
                <div class="stat-label">Mock Data Points</div>
            </div>
        </div>

        <div class="main-grid">
            <div class="card map-section">
                <h2>📍 Suggested Locations Map</h2>
                <div id="map"></div>
                <div id="mapInfo" style="color: #666; font-size: 0.9em;">Run a query to see suggested locations on the map</div>
            </div>

            <div class="card query-section">
                <div class="instructions">
                    <strong>💡 How to use:</strong> Enter a natural language query about retail site selection. The system will analyze demographics, nearby businesses, properties, and competitive threats to provide recommendations.
                </div>

                <div class="tabs">
                    <button class="tab active" onclick="switchTab('query')">Query</button>
                    <button class="tab" onclick="switchTab('samples')">Samples</button>
                    <button class="tab" onclick="switchTab('tools')">Tools</button>
                </div>

                <div id="query" class="tab-content active">
                    <h2>Natural Language Query</h2>
                    <div class="form-group">
                        <label for="query">What would you like to know about retail site selection?</label>
                        <textarea id="query" placeholder="e.g., Find luxury retail locations in London with high foot traffic..."></textarea>
                    </div>

                    <div class="form-group">
                        <label for="brand_vibe">Brand Vibe (optional)</label>
                        <select id="brand_vibe">
                            <option value="mixed">Mixed</option>
                            <option value="luxury">Luxury</option>
                            <option value="budget">Budget</option>
                            <option value="trendy">Trendy</option>
                            <option value="traditional">Traditional</option>
                        </select>
                    </div>

                    <button onclick="submitQuery()" id="queryBtn">🚀 Analyze Location</button>

                    <div id="queryResults" class="results" style="display:none;">
                        <div id="queryContent"></div>
                        <div id="swotResults" style="margin-top: 20px;"></div>
                    </div>
                </div>

                <div id="samples" class="tab-content">
                    <h2>Sample Queries</h2>
                    <p style="color: #666; margin-bottom: 15px;">Click on any query to populate the query field:</p>
                    <div id="sampleList"></div>
                </div>

                <div id="tools" class="tab-content">
                    <h2>Individual Tools</h2>
                    
                    <button onclick="switchTool('demographic')" style="width: 100%; margin-bottom: 10px;">📊 Demographic Analysis</button>
                    <button onclick="switchTool('poi')" style="width: 100%; margin-bottom: 10px;">🏬 POI Search</button>
                    <button onclick="switchTool('property')" style="width: 100%; margin-bottom: 10px;">🏢 Property Search</button>
                    <button onclick="switchTool('spatial')" style="width: 100%; margin-bottom: 10px;">📍 Spatial Analysis</button>

                    <div id="toolResults" style="margin-top: 20px;"></div>
                </div>
            </div>
        </div>

        <footer>
            <p>GeoSelect © 2024 | Local Development Version | <a href="/api/info" style="color: inherit;">API Info</a></p>
        </footer>
    </div>

    <script>
        let queryCount = 0;
        let map = null;
        let markers = [];

        // Initialize map
        function initMap() {
            if (map) return;
            map = L.map('map').setView([53.8008, -1.5491], 6);
            L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                attribution: '© OpenStreetMap contributors',
                maxZoom: 19
            }).addTo(map);
        }

        // Add markers to map
        function addMarkers(locations) {
            markers.forEach(m => map.removeLayer(m));
            markers = [];

            locations.forEach((loc, idx) => {
                const marker = L.marker([loc.latitude, loc.longitude])
                    .bindPopup(`<strong>${loc.name || 'Location ' + (idx + 1)}</strong><br/>Score: ${(loc.score || 0).toFixed(2)}`)
                    .addTo(map);
                markers.push(marker);
            });

            if (locations.length > 0) {
                const bounds = L.latLngBounds(locations.map(l => [l.latitude, l.longitude]));
                map.fitBounds(bounds, {padding: [50, 50]});
            }
        }

        // Extract locations from response
        function extractLocations(result) {
            const locations = [];
            
            if (result.analysis && result.analysis.location) {
                locations.push({
                    name: result.analysis.location.city || 'Analyzed Location',
                    latitude: result.analysis.location.latitude,
                    longitude: result.analysis.location.longitude,
                    score: 0.8
                });
            }
            
            // Also extract from reasoning log if available
            if (result.tool_results && result.tool_results.search_results) {
                result.tool_results.search_results.forEach(prop => {
                    locations.push({
                        name: prop.name || 'Property',
                        latitude: prop.latitude,
                        longitude: prop.longitude,
                        score: Math.random() * 0.5 + 0.5
                    });
                });
            }
            
            return locations;
        }

        // Format SWOT analysis
        function formatSWOT(swot) {
            if (!swot || !swot.analysis) return '';
            
            const analysis = swot.analysis;
            let html = '<h3 style="margin-top: 20px; color: #333;">📋 SWOT Analysis</h3>';
            
            html += '<div class="swot-container">';
            
            // Strengths
            html += '<div class="swot-box swot-strengths">';
            html += '<div class="swot-title">💪 Strengths</div>';
            html += '<ul class="swot-list">';
            (analysis.strengths || []).forEach(s => html += `<li>${s}</li>`);
            html += '</ul></div>';
            
            // Weaknesses
            html += '<div class="swot-box swot-weaknesses">';
            html += '<div class="swot-title">⚠️ Weaknesses</div>';
            html += '<ul class="swot-list">';
            (analysis.weaknesses || []).forEach(w => html += `<li>${w}</li>`);
            html += '</ul></div>';
            
            // Opportunities
            html += '<div class="swot-box swot-opportunities">';
            html += '<div class="swot-title">🚀 Opportunities</div>';
            html += '<ul class="swot-list">';
            (analysis.opportunities || []).forEach(o => html += `<li>${o}</li>`);
            html += '</ul></div>';
            
            // Threats
            html += '<div class="swot-box swot-threats">';
            html += '<div class="swot-title">🔴 Threats</div>';
            html += '<ul class="swot-list">';
            (analysis.threats || []).forEach(t => html += `<li>${t}</li>`);
            html += '</ul></div>';
            
            html += '</div>';
            
            // Recommendation
            if (analysis.go_no_go_recommendation) {
                const recColor = analysis.go_no_go_recommendation.includes('GO') ? '#4CAF50' : '#f44336';
                html += `<div class="recommendation-box" style="background: ${recColor};">`;
                html += `${analysis.go_no_go_recommendation}`;
                html += `</div>`;
            }
            
            return html;
        }

        async function submitQuery() {
            const query = document.getElementById('query').value;
            const brandVibe = document.getElementById('brand_vibe').value;

            if (!query.trim()) {
                alert('Please enter a query');
                return;
            }

            const btn = document.getElementById('queryBtn');
            btn.disabled = true;
            btn.textContent = '⏳ Processing...';

            try {
                initMap();
                
                const response = await fetch('/api/query', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({query, brand_vibe: brandVibe})
                });

                const result = await response.json();
                queryCount++;
                document.querySelector('.stat-number').textContent = queryCount;

                // Extract locations and add to map
                const locations = extractLocations(result);
                addMarkers(locations);
                if (locations.length > 0) {
                    document.getElementById('mapInfo').textContent = `Showing ${locations.length} suggested location(s)`;
                }

                // Generate SWOT for the main location
                if (result.analysis && result.analysis.location) {
                    const swotResult = await fetch('/api/swot/generate', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({
                            site_name: result.analysis.location.city || 'Candidate Site',
                            latitude: result.analysis.location.latitude,
                            longitude: result.analysis.location.longitude
                        })
                    });
                    const swotData = await swotResult.json();
                    result.swot = swotData;
                }

                displayResults(result);
            } catch (error) {
                displayError(error.message);
            } finally {
                btn.disabled = false;
                btn.textContent = '🚀 Analyze Location';
            }
        }

        async function loadSamples() {
            try {
                const response = await fetch('/api/samples/queries');
                const data = await response.json();
                
                const list = document.getElementById('sampleList');
                list.innerHTML = data.sample_queries.map(q => `
                    <div class="sample-query" onclick="useSample('${q.query.replace(/'/g, "\\'")}', '${q.brand_vibe || 'mixed'}')">
                        <div style="font-weight: 600;">${q.description}</div>
                        <div style="font-size: 0.9em; color: #666;">"${q.query}"</div>
                    </div>
                `).join('');
            } catch (error) {
                console.error('Error loading samples:', error);
            }
        }

        function useSample(query, brandVibe) {
            document.getElementById('query').value = query;
            document.getElementById('brand_vibe').value = brandVibe || 'mixed';
            switchTab('query');
            submitQuery();
        }

        function displayResults(result) {
            const resultsDiv = document.getElementById('queryResults');
            const contentDiv = document.getElementById('queryContent');
            const swotDiv = document.getElementById('swotResults');

            let html = '<div class="result-item success">';
            html += '<div class="result-title">✓ Analysis Complete</div>';
            
            // Display summary
            if (result.analysis) {
                html += '<div style="margin: 10px 0;">';
                html += '<strong>Intent:</strong> ' + (result.intent || 'Multi-criteria analysis') + '<br/>';
                if (result.analysis.location) {
                    html += '<strong>Location:</strong> ' + (result.analysis.location.city || 'Analyzed Location') + '<br/>';
                }
                if (result.analysis.key_insights && result.analysis.key_insights.length > 0) {
                    html += '<strong>Key Insights:</strong><ul>';
                    result.analysis.key_insights.forEach(insight => {
                        html += '<li>' + insight + '</li>';
                    });
                    html += '</ul>';
                }
                html += '</div>';
            }
            
            html += '<details style="margin-top: 10px;">';
            html += '<summary style="cursor: pointer; color: #667eea; font-weight: 500;">View Full JSON Response</summary>';
            html += '<pre style="font-size: 0.85em; color: #333; white-space: pre-wrap; word-break: break-word; background: #f5f5f5; padding: 10px; border-radius: 3px;">' + 
                    JSON.stringify(result, null, 2) + '</pre>';
            html += '</details>';
            html += '</div>';

            contentDiv.innerHTML = html;
            
            // Add SWOT analysis
            if (result.swot) {
                swotDiv.innerHTML = formatSWOT(result.swot);
            }
            
            resultsDiv.style.display = 'block';
        }

        function displayError(error) {
            const resultsDiv = document.getElementById('queryResults');
            const contentDiv = document.getElementById('queryContent');

            let html = '<div class="result-item error">';
            html += '<div class="result-title">✗ Error</div>';
            html += '<div class="result-value">' + error + '</div>';
            html += '</div>';

            contentDiv.innerHTML = html;
            resultsDiv.style.display = 'block';
        }

        function switchTab(tab) {
            document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
            document.querySelectorAll('.tab').forEach(el => el.classList.remove('active'));
            document.getElementById(tab).classList.add('active');
            event.target.classList.add('active');

            if (tab === 'samples') loadSamples();
            
            // Refresh map when switching tabs
            setTimeout(() => {
                if (map) map.invalidateSize();
            }, 100);
        }

        function switchTool(tool) {
            alert('Tool interface: ' + tool + '\\n\\nThis feature can be expanded with individual tool UIs.');
        }

        // Load initial data
        window.addEventListener('load', () => {
            document.querySelector('.tab').classList.add('active');
            initMap();
        });
    </script>
</body>
</html>
"""


@app.route('/')
def index():
    """Serve the web UI"""
    return render_template_string(HTML_TEMPLATE)


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({"error": "Internal server error"}), 500


# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    print("=" * 70)
    print("🌍 GeoSelect - Smart Site Selection Geo-Agent")
    print("=" * 70)
    print()
    print("📍 LOCAL DEVELOPMENT MODE (No AWS required)")
    print()
    print("Starting web server...")
    print()
    print("🌐 Open your browser to: http://localhost:5000")
    print()
    print("API Endpoints Available:")
    print("  - POST /api/query (Main natural language interface)")
    print("  - POST /api/demographic/query (Demographic analysis)")
    print("  - POST /api/poi/search (POI proximity search)")
    print("  - POST /api/properties/search (Property listings)")
    print("  - POST /api/spatial/distance (Distance calculations)")
    print("  - POST /api/spatial/isochrone (Travel time areas)")
    print("  - POST /api/spatial/cannibalization (Competitor analysis)")
    print("  - POST /api/synthesis/score (Multi-criteria scoring)")
    print("  - POST /api/swot/generate (SWOT analysis)")
    print()
    print("=" * 70)
    print()

    app.run(debug=True, host='localhost', port=5000, use_reloader=False)
