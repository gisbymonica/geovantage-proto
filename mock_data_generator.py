"""
Mock Data Generator for GeoSelect Local Development

Generates realistic UK retail location data for testing without AWS infrastructure.
"""

import random
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any
import math


class MockDataGenerator:
    """Generates mock demographic, POI, and property data"""

    def __init__(self):
        """Initialize with UK location data"""
        self.uk_cities = {
            'Bradford': {'lat': 53.7930, 'lon': -1.7597, 'population': 394224},
            'Leeds': {'lat': 53.8008, 'lon': -1.5491, 'population': 793139},
            'Sheffield': {'lat': 53.3811, 'lon': -1.4668, 'population': 584853},
            'Manchester': {'lat': 53.4808, 'lon': -2.2426, 'population': 547627},
            'London': {'lat': 51.5074, 'lon': -0.1278, 'population': 9002488},
        }

        self.retail_stores = [
            {'name': 'Debenhams', 'lat': 53.8008, 'lon': -1.5491, 'category': 'department_store', 'brand': 'luxury'},
            {'name': 'John Lewis', 'lat': 53.3811, 'lon': -1.4668, 'category': 'department_store', 'brand': 'luxury'},
            {'name': 'Tesco', 'lat': 53.7930, 'lon': -1.7597, 'category': 'supermarket', 'brand': 'budget'},
            {'name': 'ASOS', 'lat': 51.5074, 'lon': -0.1278, 'category': 'clothing', 'brand': 'trendy'},
            {'name': 'H&M', 'lat': 53.4808, 'lon': -2.2426, 'category': 'clothing', 'brand': 'budget'},
            {'name': 'Marks & Spencer', 'lat': 53.8008, 'lon': -1.5491, 'category': 'department_store', 'brand': 'mixed'},
            {'name': 'Next', 'lat': 53.3811, 'lon': -1.4668, 'category': 'clothing', 'brand': 'mixed'},
            {'name': 'Topshop', 'lat': 51.5074, 'lon': -0.1278, 'category': 'clothing', 'brand': 'trendy'},
            {'name': 'River Island', 'lat': 53.7930, 'lon': -1.7597, 'category': 'clothing', 'brand': 'mixed'},
            {'name': 'Zara', 'lat': 53.4808, 'lon': -2.2426, 'category': 'clothing', 'brand': 'luxury'},
        ]

        self.pois = [
            {'name': 'Café Coffee', 'lat': 53.8008, 'lon': -1.5491, 'category': 'cafe', 'rating': 4.5},
            {'name': 'Fitness Zone Gym', 'lat': 53.7930, 'lon': -1.7597, 'category': 'gym', 'rating': 4.2},
            {'name': 'Shopping Mall', 'lat': 53.3811, 'lon': -1.4668, 'category': 'shopping_center', 'rating': 4.3},
            {'name': 'Metro Station', 'lat': 53.4808, 'lon': -2.2426, 'category': 'transit', 'rating': 4.0},
            {'name': 'Park Central', 'lat': 51.5074, 'lon': -0.1278, 'category': 'park', 'rating': 4.7},
        ]

        self.properties = [
            {'name': 'High Street Office', 'address': 'Leeds City Center', 'lat': 53.8008, 'lon': -1.5491,
             'size_sqm': 2000, 'price_pcm': 25000, 'type': 'office'},
            {'name': 'Retail Unit 42', 'address': 'Bradford Shopping District', 'lat': 53.7930, 'lon': -1.7597,
             'size_sqm': 1500, 'price_pcm': 18000, 'type': 'retail'},
            {'name': 'Commercial Space', 'address': 'Sheffield City Center', 'lat': 53.3811, 'lon': -1.4668,
             'size_sqm': 3000, 'price_pcm': 35000, 'type': 'commercial'},
            {'name': 'Prime Location', 'address': 'Manchester Arndale', 'lat': 53.4808, 'lon': -2.2426,
             'size_sqm': 2500, 'price_pcm': 30000, 'type': 'retail'},
            {'name': 'West End Storefront', 'address': 'London West End', 'lat': 51.5074, 'lon': -0.1278,
             'size_sqm': 1200, 'price_pcm': 50000, 'type': 'retail'},
        ]

    def get_sample_locations(self) -> List[Dict[str, Any]]:
        """Return sample UK cities for testing"""
        locations = []
        for city, data in self.uk_cities.items():
            locations.append({
                'name': city,
                'latitude': data['lat'],
                'longitude': data['lon'],
                'population': data['population']
            })
        return locations

    def generate_demographics(self, lat: float, lon: float, radius_m: int = 1000) -> Dict[str, Any]:
        """Generate realistic demographic data for a location"""
        # Find nearest city
        nearest_city = self._find_nearest_city(lat, lon)
        city_data = self.uk_cities[nearest_city]

        # Generate demographics based on proximity to nearest major city
        distance_to_city_km = self._haversine_distance(
            (lat, lon),
            (city_data['lat'], city_data['lon'])
        ) / 1000

        # Create demographic profile
        base_population = city_data['population'] / 100  # Scale down for local area
        decay_factor = max(0.1, 1 - (distance_to_city_km / 20))  # Decay with distance

        return {
            'location': nearest_city,
            'latitude': lat,
            'longitude': lon,
            'demographics': {
                'total_population': int(base_population * decay_factor),
                'age_groups': {
                    '0-18': int(base_population * decay_factor * 0.22),
                    '19-35': int(base_population * decay_factor * 0.28),
                    '36-50': int(base_population * decay_factor * 0.25),
                    '51-65': int(base_population * decay_factor * 0.18),
                    '65+': int(base_population * decay_factor * 0.07),
                },
                'income_distribution': {
                    'low_income': random.randint(15, 25),  # percentage
                    'middle_income': random.randint(50, 65),
                    'high_income': random.randint(10, 25),
                },
                'employment_rate': round(random.uniform(0.70, 0.85), 2),
                'education_level': {
                    'primary': random.randint(10, 20),
                    'secondary': random.randint(40, 50),
                    'tertiary': random.randint(25, 35),
                }
            },
            'footfall_estimate': int(base_population * decay_factor * random.uniform(0.05, 0.15)),
            'data_quality': 'simulated',
            'timestamp': datetime.utcnow().isoformat()
        }

    def generate_pois(self, lat: float, lon: float, radius_m: int = 1000,
                      categories: List[str] = None) -> Dict[str, Any]:
        """Generate POI data near a location"""
        if categories is None:
            categories = ['all']

        pois_in_radius = []
        for poi in self.pois:
            distance = self._haversine_distance((lat, lon), (poi['lat'], poi['lon']))
            if distance <= radius_m:
                if 'all' in categories or poi['category'] in categories:
                    pois_in_radius.append({
                        **poi,
                        'distance_m': int(distance)
                    })

        # Add some random additional POIs
        for _ in range(random.randint(3, 8)):
            random_poi = random.choice(self.pois)
            if 'all' in categories or random_poi['category'] in categories:
                offset_lat = lat + random.uniform(-0.01, 0.01)
                offset_lon = lon + random.uniform(-0.01, 0.01)
                distance = self._haversine_distance((lat, lon), (offset_lat, offset_lon))
                if distance <= radius_m:
                    pois_in_radius.append({
                        'name': f"{random_poi['name']} #{random.randint(1, 100)}",
                        'lat': offset_lat,
                        'lon': offset_lon,
                        'category': random_poi['category'],
                        'rating': round(random.uniform(3.5, 5.0), 1),
                        'distance_m': int(distance)
                    })

        # Group by category
        by_category = {}
        for poi in pois_in_radius:
            cat = poi['category']
            if cat not in by_category:
                by_category[cat] = []
            by_category[cat].append(poi)

        return {
            'latitude': lat,
            'longitude': lon,
            'search_radius_m': radius_m,
            'total_pois': len(pois_in_radius),
            'by_category': by_category,
            'pois': pois_in_radius,
            'timestamp': datetime.utcnow().isoformat()
        }

    def generate_properties(self, lat: float, lon: float, radius_m: int = 5000,
                           min_price: float = None, max_price: float = None,
                           property_type: str = None) -> Dict[str, Any]:
        """Generate property listing data"""
        properties_in_radius = []

        for prop in self.properties:
            distance = self._haversine_distance((lat, lon), (prop['lat'], prop['lon']))
            if distance <= radius_m:
                # Apply filters
                if min_price and prop['price_pcm'] < min_price:
                    continue
                if max_price and prop['price_pcm'] > max_price:
                    continue
                if property_type and prop['type'] != property_type:
                    continue

                properties_in_radius.append({
                    **prop,
                    'distance_m': int(distance),
                    'availability': 'available' if random.random() > 0.3 else 'viewable'
                })

        # Add random properties
        for _ in range(random.randint(2, 5)):
            random_prop = random.choice(self.properties)
            offset_lat = lat + random.uniform(-0.02, 0.02)
            offset_lon = lon + random.uniform(-0.02, 0.02)
            distance = self._haversine_distance((lat, lon), (offset_lat, offset_lon))

            if distance <= radius_m:
                new_prop = {
                    'name': f"Property #{random.randint(1000, 9999)}",
                    'address': f"{random.choice(list(self.uk_cities.keys()))} Area",
                    'lat': offset_lat,
                    'lon': offset_lon,
                    'size_sqm': random.randint(1000, 5000),
                    'price_pcm': random.randint(15000, 55000),
                    'type': random_prop['type'],
                    'distance_m': int(distance),
                    'availability': 'available' if random.random() > 0.3 else 'viewable'
                }

                if min_price and new_prop['price_pcm'] < min_price:
                    continue
                if max_price and new_prop['price_pcm'] > max_price:
                    continue
                if property_type and new_prop['type'] != property_type:
                    continue

                properties_in_radius.append(new_prop)

        return {
            'latitude': lat,
            'longitude': lon,
            'search_radius_m': radius_m,
            'total_properties': len(properties_in_radius),
            'properties': sorted(properties_in_radius, key=lambda x: x['distance_m']),
            'timestamp': datetime.utcnow().isoformat()
        }

    def generate_cannibalization_competitors(self, lat: float, lon: float,
                                            distance_threshold_m: int = 1000) -> List[Dict[str, Any]]:
        """Generate competing stores within distance threshold"""
        competitors = []

        for store in self.retail_stores:
            distance = self._haversine_distance((lat, lon), (store['lat'], store['lon']))
            if distance <= distance_threshold_m:
                risk_level = self._calculate_risk_level(distance, distance_threshold_m)
                competitors.append({
                    **store,
                    'distance_m': int(distance),
                    'risk_level': risk_level,
                    'risk_score': self._calculate_risk_score(distance, distance_threshold_m)
                })

        return sorted(competitors, key=lambda x: x['distance_m'])

    def _find_nearest_city(self, lat: float, lon: float) -> str:
        """Find nearest major city"""
        min_distance = float('inf')
        nearest = 'London'

        for city, data in self.uk_cities.items():
            distance = self._haversine_distance((lat, lon), (data['lat'], data['lon']))
            if distance < min_distance:
                min_distance = distance
                nearest = city

        return nearest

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

    def _calculate_risk_level(self, distance_m: float, threshold_m: float) -> str:
        """Determine risk level based on distance"""
        if distance_m < 250:
            return 'CRITICAL'
        elif distance_m < 500:
            return 'HIGH'
        elif distance_m < 1000:
            return 'MEDIUM'
        else:
            return 'LOW'

    def _calculate_risk_score(self, distance_m: float, threshold_m: float) -> float:
        """Calculate risk score (0-1)"""
        if distance_m < 250:
            return 0.95
        elif distance_m < 500:
            return 0.75
        elif distance_m < 1000:
            return 0.50
        else:
            return 0.15

    def generate_scores(self, lat: float, lon: float, brand_vibe: str = 'mixed') -> Dict[str, Any]:
        """Generate multi-criteria location scores"""
        demographics = self.generate_demographics(lat, lon)
        pois = self.generate_pois(lat, lon)
        competitors = self.generate_cannibalization_competitors(lat, lon)

        # Calculate base scores
        demo_score = min(1.0, demographics['demographics']['total_population'] / 500000)
        poi_score = min(1.0, pois['total_pois'] / 50)
        street_presence_score = 0.85 if len(competitors) > 0 else 0.60
        growth_score = round(random.uniform(0.40, 0.95), 2)

        # Apply brand vibe weighting
        if brand_vibe == 'luxury':
            vibe_multiplier = 1.2 if demo_score['demographics']['income_distribution']['high_income'] > 20 else 0.8
        elif brand_vibe == 'budget':
            vibe_multiplier = 1.2 if demo_score['demographics']['income_distribution']['low_income'] > 20 else 0.8
        elif brand_vibe == 'trendy':
            age_score = demographics['demographics']['age_groups']['19-35'] / demographics['demographics']['total_population']
            vibe_multiplier = 1.2 if age_score > 0.25 else 0.8
        else:
            vibe_multiplier = 1.0

        overall_score = round(min(1.0, (demo_score * 0.3 + poi_score * 0.3 + street_presence_score * 0.25 + growth_score * 0.15) * vibe_multiplier), 2)

        return {
            'latitude': lat,
            'longitude': lon,
            'brand_vibe': brand_vibe,
            'overall_score': overall_score,
            'scores': {
                'demographics': round(demo_score, 2),
                'pois': round(poi_score, 2),
                'street_presence': round(street_presence_score, 2),
                'growth_potential': growth_score
            },
            'recommendation': 'STRONG' if overall_score > 0.75 else 'MODERATE' if overall_score > 0.50 else 'WEAK',
            'timestamp': datetime.utcnow().isoformat()
        }

