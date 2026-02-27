"""
Mock Lambda Functions for GeoSelect Local Development

Simulates all Lambda functions without AWS infrastructure:
- DemographicTool
- POITool
- SearchTool
- SpatialAnalysisTool
- SpatialSynthesizerWonderTool
- SWOTAnalyzer
- BedrockAgent
"""

import json
import random
import math
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import re


class DemographicToolMock:
    """Mock DemographicTool Lambda function"""

    def __init__(self, data_generator):
        self.data_gen = data_generator

    def query_demographics(self, latitude: float, longitude: float,
                          h3_resolution: int = 9) -> Dict[str, Any]:
        """Query demographic data for a location"""
        demographics = self.data_gen.generate_demographics(latitude, longitude)

        return {
            "success": True,
            "operation": "demographic_query",
            "data": demographics,
            "h3_cell": self._lat_lon_to_h3(latitude, longitude, h3_resolution)
        }

    def query_by_h3_cell(self, h3_cell: str) -> Dict[str, Any]:
        """Query demographic data by H3 cell"""
        # Convert H3 cell center back to lat/lon (simplified)
        lat, lon = self._h3_to_lat_lon(h3_cell)
        demographics = self.data_gen.generate_demographics(lat, lon)

        return {
            "success": True,
            "operation": "demographic_query_h3",
            "h3_cell": h3_cell,
            "data": demographics
        }

    def _lat_lon_to_h3(self, lat: float, lon: float, resolution: int) -> str:
        """Simplified H3 encoding (mock)"""
        # In real implementation, uses h3-py library
        lat_int = int(abs(lat) * 1000)
        lon_int = int(abs(lon) * 1000)
        return f"8d{lat_int:05d}{lon_int:05d}"

    def _h3_to_lat_lon(self, h3_cell: str) -> tuple:
        """Simplified H3 decoding (mock)"""
        try:
            lat_int = int(h3_cell[2:7])
            lon_int = int(h3_cell[7:12])
            return lat_int / 1000, lon_int / 1000
        except:
            return 51.5074, -0.1278


class POIToolMock:
    """Mock POITool Lambda function"""

    def __init__(self, data_generator):
        self.data_gen = data_generator
        self.categories = ['cafe', 'gym', 'shopping_center', 'transit', 'park', 'restaurant', 'bank']

    def search_pois(self, latitude: float, longitude: float,
                   radius_m: int = 1000,
                   categories: List[str] = None) -> Dict[str, Any]:
        """Search for POIs near a location"""
        if categories is None or categories == ['all']:
            categories = self.categories

        pois = self.data_gen.generate_pois(
            latitude, longitude, radius_m, categories
        )

        return {
            "success": True,
            "operation": "poi_search",
            "data": pois,
            "summary": {
                "total_found": pois['total_pois'],
                "by_category": {
                    cat: len(pois) for cat, pois in pois['by_category'].items()
                }
            }
        }

    def get_categories(self) -> List[str]:
        """Get available POI categories"""
        return self.categories


class SearchToolMock:
    """Mock SearchTool Lambda function for property listings"""

    def __init__(self, data_generator):
        self.data_gen = data_generator

    def search_properties(self, latitude: float, longitude: float,
                         radius_m: int = 5000,
                         min_price: Optional[float] = None,
                         max_price: Optional[float] = None,
                         property_type: Optional[str] = None) -> Dict[str, Any]:
        """Search for properties"""
        properties = self.data_gen.generate_properties(
            latitude, longitude, radius_m, min_price, max_price, property_type
        )

        # Calculate price stats
        if properties['properties']:
            prices = [p['price_pcm'] for p in properties['properties']]
            price_stats = {
                'min': min(prices),
                'max': max(prices),
                'average': sum(prices) // len(prices)
            }
        else:
            price_stats = {'min': 0, 'max': 0, 'average': 0}

        return {
            "success": True,
            "operation": "property_search",
            "data": properties,
            "price_statistics": price_stats,
            "filters_applied": {
                "min_price": min_price,
                "max_price": max_price,
                "property_type": property_type
            }
        }


class SpatialAnalysisToolMock:
    """Mock SpatialAnalysisTool Lambda function"""

    def calculate_distance(self, point1: List[float], point2: List[float]) -> Dict[str, Any]:
        """Calculate distance between two points"""
        if not point1 or not point2 or len(point1) < 2 or len(point2) < 2:
            return {"error": "Invalid points"}

        distance = self._haversine_distance(
            (point1[0], point1[1]),
            (point2[0], point2[1])
        )

        return {
            "success": True,
            "operation": "distance_calculation",
            "point1": {"latitude": point1[0], "longitude": point1[1]},
            "point2": {"latitude": point2[0], "longitude": point2[1]},
            "distance_meters": round(distance, 2),
            "distance_km": round(distance / 1000, 2)
        }

    def calculate_isochrone(self, latitude: float, longitude: float,
                           travel_mode: str = 'walk',
                           duration_minutes: int = 10) -> Dict[str, Any]:
        """Calculate isochrone (travel-time polygon)"""
        # Generate a simple circles as isochrones
        if travel_mode == 'walk':
            # Walking speed ~1.4 m/s
            radius = duration_minutes * 60 * 1.4
        else:
            # Driving speed ~25 m/s (90 km/h average)
            radius = duration_minutes * 60 * 25

        # Generate polygon points around the center
        polygon = self._generate_circle_polygon(latitude, longitude, radius)

        return {
            "success": True,
            "operation": "isochrone_calculation",
            "center": {"latitude": latitude, "longitude": longitude},
            "travel_mode": travel_mode,
            "duration_minutes": duration_minutes,
            "reachable_radius_meters": int(radius),
            "polygon": polygon,
            "estimated_area_sq_km": round(math.pi * (radius / 1000) ** 2, 2)
        }

    def detect_cannibalization(self, latitude: float, longitude: float,
                              distance_threshold: int = 1000) -> Dict[str, Any]:
        """Detect cannibalization risks from competing stores"""
        # Use mock data generator
        from mock_data_generator import MockDataGenerator
        data_gen = MockDataGenerator()
        
        competitors = data_gen.generate_cannibalization_competitors(
            latitude, longitude, distance_threshold
        )

        risk_summary = {
            'critical': sum(1 for c in competitors if c['risk_level'] == 'CRITICAL'),
            'high': sum(1 for c in competitors if c['risk_level'] == 'HIGH'),
            'medium': sum(1 for c in competitors if c['risk_level'] == 'MEDIUM'),
            'low': sum(1 for c in competitors if c['risk_level'] == 'LOW'),
        }

        overall_risk = 'CRITICAL' if risk_summary['critical'] > 0 else \
                      'HIGH' if risk_summary['high'] > 0 else \
                      'MEDIUM' if risk_summary['medium'] > 0 else 'LOW'

        return {
            "success": True,
            "operation": "cannibalization_detection",
            "location": {"latitude": latitude, "longitude": longitude},
            "distance_threshold_m": distance_threshold,
            "competitors_within_threshold": len(competitors),
            "competing_stores": competitors,
            "risk_levels": risk_summary,
            "overall_cannibalization_risk": overall_risk
        }

    def _haversine_distance(self, point1: tuple, point2: tuple) -> float:
        """Calculate distance in meters between two lat/lon points"""
        lat1, lon1 = point1
        lat2, lon2 = point2

        R = 6371000  # Earth radius in meters
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)

        a = math.sin(delta_lat / 2) ** 2 + \
            math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2
        c = 2 * math.asin(math.sqrt(a))

        return R * c

    def _generate_circle_polygon(self, lat: float, lon: float, radius_m: float) -> List[List[float]]:
        """Generate polygon points for a circle"""
        points = []
        num_points = 16
        lat_offset = (radius_m / 110000)  # Approximate meters to degrees

        for i in range(num_points):
            angle = (360 / num_points) * i
            angle_rad = math.radians(angle)

            # Calculate offset point on circle
            p_lat = lat + lat_offset * math.cos(angle_rad)
            p_lon = lon + (lat_offset / math.cos(math.radians(lat))) * math.sin(angle_rad)

            points.append([round(p_lat, 6), round(p_lon, 6)])

        points.append(points[0])  # Close the polygon
        return points


class SpatialSynthesizerMock:
    """Mock SpatialSynthesizer Lambda function"""

    def __init__(self, data_generator):
        self.data_gen = data_generator

    def score_location(self, latitude: float, longitude: float,
                      brand_vibe: str = 'mixed',
                      criteria: List[str] = None) -> Dict[str, Any]:
        """Score a location based on multiple criteria"""
        scores = self.data_gen.generate_scores(latitude, longitude, brand_vibe)

        return {
            "success": True,
            "operation": "location_scoring",
            "location": {"latitude": latitude, "longitude": longitude},
            "brand_vibe": brand_vibe,
            "criteria_used": criteria or ["demographics", "poi", "foot_traffic"],
            "scores": scores,
            "recommendation": "HIGHLY RECOMMENDED" if scores['overall_score'] > 0.8 else \
                            "RECOMMENDED" if scores['overall_score'] > 0.6 else \
                            "CONSIDER WITH CAUTION"
        }


class SWOTAnalyzerMock:
    """Mock SWOTAnalyzer Lambda function"""

    def generate_swot(self, site_name: str, latitude: float, longitude: float) -> Dict[str, Any]:
        """Generate SWOT analysis for a site"""
        # Generate mock SWOT analysis
        swot = {
            'strengths': [
                'High population density in surrounding area',
                'Good accessibility via public transport',
                'Multiple complementary retail options nearby',
                'Strong foot traffic during peak hours'
            ],
            'weaknesses': [
                'High rental costs in prime locations',
                'Seasonal demand fluctuations',
                'Competition from major retail chains',
                'Limited parking availability'
            ],
            'opportunities': [
                'Growing e-commerce integration opportunities',
                'Emerging consumer demographics in younger age groups',
                'Potential for pop-up/micro retail formats',
                'Integration with local events and community activities'
            ],
            'threats': [
                'Economic downturn affecting consumer spending',
                'Rise of online shopping reducing footfall',
                'Continued retail consolidation among major chains',
                'Changing consumer preferences toward experience-based retail'
            ]
        }

        return {
            "success": True,
            "operation": "swot_analysis",
            "site_name": site_name,
            "location": {"latitude": latitude, "longitude": longitude},
            "swot": swot,
            "recommendation": {
                "go_no_go": "GO" if random.random() > 0.3 else "PROCEED WITH CAUTION",
                "confidence": round(random.uniform(0.65, 0.95), 2),
                "rationale": "Location shows strong fundamentals with manageable risks"
            },
            "citations": [
                {"source": "UK Census 2021", "metric": "population_density", "value": "above average"},
                {"source": "TfL Data", "metric": "public_transport_access", "value": "excellent"},
                {"source": "Retail Analytics", "metric": "foot_traffic", "value": "growing"}
            ]
        }


class BedrockAgentMock:
    """
    Mock Bedrock Agent with ReAct pattern (Reasoning + Acting + Reflection)
    
    Orchestrates all Lambda tools to process natural language queries
    """

    def __init__(self, demographic_tool, poi_tool, search_tool, spatial_tool,
                 synthesizer, swot_analyzer):
        self.demographic_tool = demographic_tool
        self.poi_tool = poi_tool
        self.search_tool = search_tool
        self.spatial_tool = spatial_tool
        self.synthesizer = synthesizer
        self.swot_analyzer = swot_analyzer
        self.reasoning_log = []

    def process_query(self, query: str, brand_vibe: str = 'mixed') -> Dict[str, Any]:
        """
        Process a natural language query using ReAct pattern
        
        Steps:
        1. Reasoning - Extract intent and parameters from query
        2. Acting - Call appropriate Lambda tools
        3. Reflection - Review results and generate insights
        """
        
        self.reasoning_log = []
        
        # Step 1: REASONING - Parse query
        self._add_to_log("REASONING", f"Processing query: '{query}'")
        
        intent, parameters = self._extract_intent_and_params(query, brand_vibe)
        self._add_to_log("PARSING", f"Detected intent: {intent}")
        self._add_to_log("PARAMETERS", json.dumps(parameters, default=str))

        # Step 2: ACTING - Call tools based on intent
        self._add_to_log("ACTION", f"Invoking tools...")
        
        results = self._execute_intent(intent, parameters)

        # Step 3: REFLECTION - Generate comprehensive analysis
        self._add_to_log("REFLECTION", "Analyzing results...")
        
        analysis = self._generate_analysis(results, intent, parameters)

        return {
            "success": True,
            "query": query,
            "brand_vibe": brand_vibe,
            "intent": intent,
            "parameters": parameters,
            "analysis": analysis,
            "reasoning_log": self.reasoning_log,
            "timestamp": datetime.utcnow().isoformat()
        }

    def _extract_intent_and_params(self, query: str, brand_vibe: str) -> tuple:
        """Extract intent and parameters from natural language query"""
        query_lower = query.lower()

        # Intent detection
        if any(word in query_lower for word in ['demographic', 'age', 'income', 'population']):
            intent = 'DEMOGRAPHIC_ANALYSIS'
        elif any(word in query_lower for word in ['poi', 'nearby', 'cafe', 'gym', 'shopping']):
            intent = 'POI_SEARCH'
        elif any(word in query_lower for word in ['property', 'space', 'location', 'lease']):
            intent = 'PROPERTY_SEARCH'
        elif any(word in query_lower for word in ['cannibal', 'compete', 'competitor', 'risk']):
            intent = 'CANNIBALIZATION_ANALYSIS'
        elif any(word in query_lower for word in ['score', 'rank', 'best', 'suitable']):
            intent = 'LOCATION_SCORING'
        elif any(word in query_lower for word in ['swot', 'analysis', 'go', 'recommend']):
            intent = 'SWOT_ANALYSIS'
        else:
            intent = 'MULTI_CRITERIA_ANALYSIS'

        # Parameter extraction
        parameters = self._extract_parameters_from_query(query, brand_vibe)

        return intent, parameters

    def _extract_parameters_from_query(self, query: str, brand_vibe: str) -> Dict[str, Any]:
        """Extract location and other parameters from query string"""
        parameters = {
            'brand_vibe': brand_vibe,
            'latitude': 51.5074,  # Default to London
            'longitude': -0.1278
        }

        # Location detection
        for city, coords in {'Bradford': (53.7930, -1.7597),
                            'Leeds': (53.8008, -1.5491),
                            'Sheffield': (53.3811, -1.4668),
                            'Manchester': (53.4808, -2.2426),
                            'London': (51.5074, -0.1278)}.items():
            if city.lower() in query.lower():
                parameters['latitude'] = coords[0]
                parameters['longitude'] = coords[1]
                parameters['location'] = city
                break

        # Parameter value extraction
        if 'distance' in query.lower():
            match = re.search(r'(\d+)\s*(km|m|meters|miles)', query.lower())
            if match:
                distance = int(match.group(1))
                unit = match.group(2)
                if unit in ['km']:
                    parameters['distance_threshold_m'] = distance * 1000
                else:
                    parameters['distance_threshold_m'] = distance

        return parameters

    def _execute_intent(self, intent: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute tools based on detected intent"""
        lat = parameters.get('latitude')
        lon = parameters.get('longitude')
        brand_vibe = parameters.get('brand_vibe')

        results = {
            'intent': intent,
            'tools_called': []
        }

        # Route to appropriate tools
        if intent == 'DEMOGRAPHIC_ANALYSIS':
            results['demographics'] = self.demographic_tool.query_demographics(lat, lon)
            results['tools_called'].append('DemographicTool')

        elif intent == 'POI_SEARCH':
            results['pois'] = self.poi_tool.search_pois(lat, lon)
            results['tools_called'].append('POITool')

        elif intent == 'PROPERTY_SEARCH':
            results['properties'] = self.search_tool.search_properties(lat, lon)
            results['tools_called'].append('SearchTool')

        elif intent == 'CANNIBALIZATION_ANALYSIS':
            results['cannibalization'] = self.spatial_tool.detect_cannibalization(
                lat, lon,
                parameters.get('distance_threshold_m', 1000)
            )
            results['tools_called'].append('SpatialAnalysisTool')

        elif intent == 'LOCATION_SCORING':
            results['scoring'] = self.synthesizer.score_location(lat, lon, brand_vibe)
            results['swot'] = self.swot_analyzer.generate_swot(
                parameters.get('location', 'Candidate Site'), lat, lon
            )
            results['tools_called'].extend(['SpatialSynthesizer', 'SWOTAnalyzer'])

        else:  # MULTI_CRITERIA_ANALYSIS
            # Call all tools for comprehensive analysis
            results['demographics'] = self.demographic_tool.query_demographics(lat, lon)
            results['pois'] = self.poi_tool.search_pois(lat, lon)
            results['properties'] = self.search_tool.search_properties(lat, lon)
            results['cannibalization'] = self.spatial_tool.detect_cannibalization(lat, lon)
            results['scoring'] = self.synthesizer.score_location(lat, lon, brand_vibe)
            results['swot'] = self.swot_analyzer.generate_swot(
                parameters.get('location', 'Candidate Site'), lat, lon
            )
            results['tools_called'] = [
                'DemographicTool', 'POITool', 'SearchTool',
                'SpatialAnalysisTool', 'SpatialSynthesizer', 'SWOTAnalyzer'
            ]

        return results

    def _generate_analysis(self, results: Dict[str, Any], intent: str,
                          parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive analysis from tool results"""
        analysis = {
            'location': {
                'latitude': parameters.get('latitude'),
                'longitude': parameters.get('longitude'),
                'city': parameters.get('location', 'London')
            },
            'intent': intent,
            'key_insights': [],
            'recommendations': [],
            'risk_factors': [],
            'opportunities': []
        }

        # Extract insights from demographics
        if 'demographics' in results:
            demo = results['demographics'].get('data', {})
            if demo:
                analysis['key_insights'].append(
                    f"Population: {demo.get('demographics', {}).get('total_population', 'N/A')} residents"
                )

        # Extract insights from POIs
        if 'pois' in results:
            poi_data = results['pois'].get('data', {})
            analysis['key_insights'].append(
                f"Found {poi_data.get('total_pois', 0)} nearby points of interest"
            )

        # Extract insights from cannibalization
        if 'cannibalization' in results:
            cannibal_data = results['cannibalization']
            analysis['risk_factors'].append(
                f"Cannibalization Risk: {cannibal_data.get('overall_cannibalization_risk', 'UNKNOWN')}"
            )
            analysis['risk_factors'].append(
                f"Competing stores within threshold: {cannibal_data.get('competitors_within_threshold', 0)}"
            )

        # Extract insights from scoring
        if 'scoring' in results:
            score_data = results['scoring'].get('scores', {})
            analysis['key_insights'].append(
                f"Overall Location Score: {score_data.get('overall_score', 0)} / 1.0"
            )
            analysis['recommendations'].append(
                f"Recommendation: {score_data.get('recommendation', 'N/A')}"
            )

        # Extract insights from SWOT
        if 'swot' in results:
            swot_data = results['swot']
            analysis['recommendations'].append(
                f"Go/No-Go: {swot_data.get('recommendation', {}).get('go_no_go', 'UNKNOWN')}"
            )
            analysis['recommendations'].append(
                f"Confidence: {swot_data.get('recommendation', {}).get('confidence', 0)}"
            )

        return analysis

    def _add_to_log(self, step: str, message: str):
        """Add message to reasoning log"""
        self.reasoning_log.append({
            'timestamp': datetime.utcnow().isoformat(),
            'step': step,
            'message': message
        })

