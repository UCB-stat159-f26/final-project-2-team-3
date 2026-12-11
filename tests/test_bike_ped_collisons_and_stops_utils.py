from pathlib import Path

from src.bike_ped_collisons_and_stops_utils import (
	_extract_lat_long_from_response,
	map_all_intersections_to_coords,
	load_area_polygons,
	lat_long_to_area
)

# Get project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Construct path to GeoJSON file
GEOJSON_PATH = PROJECT_ROOT / "data" / "processed" / "berkeley_areas.geojson"

# Load polygons
AREA_POLYGONS = load_area_polygons(GEOJSON_PATH)

def test_lat_long_to_area():
	lats = [100, 37.8721035, 37.8721035, 37.8649007, 37.8625029]
	longs = [100, -122.2684166, -122.2684166, -122.2744733, -122.2672767]

	expected_areas = [None, 'Downtown Berkeley', 'Downtown Berkeley', 'Downtown Berkeley', 'Southside / Telegraph']

	i = 0
	for lat, long in zip(lats, longs):
		area = lat_long_to_area(lat, long, AREA_POLYGONS)
		assert area == expected_areas[i]
		i += 1

def test_map_all_intersections_to_coords():
	all_common_intersections = ['Adeline Street & Harmon Street', 'Adeline Street & Harmon Street', 'San Pablo Avenue']
	
	lat_mapping = {
		'Adeline Street & Harmon Street': 37.8284587,
		'San Pablo Avenue': 37.8663735
	}
	long_mapping = {
		'Adeline Street & Harmon Street': -122.2793216,
		'San Pablo Avenue': -122.2913482
	}

	all_lats, all_longs = map_all_intersections_to_coords(all_common_intersections, lat_mapping, long_mapping)

	expected_lats = [37.8284587, 37.8284587,  37.8663735]
	expected_longs = [-122.2793216, -122.2793216, -122.2913482]

	assert all_lats == expected_lats
	assert all_longs == expected_longs
	
def test_extract_lat_long_from_response():
	request_json = {
		'results': [{'address_components': [{'long_name': 'Adeline Street',
			 'short_name': 'Adeline St',
			 'types': ['route']},
			{'long_name': 'Alameda County',
			 'short_name': 'Alameda County',
			 'types': ['administrative_area_level_2', 'political']},
			{'long_name': 'California',
			 'short_name': 'CA',
			 'types': ['administrative_area_level_1', 'political']},
			{'long_name': 'United States',
			 'short_name': 'US',
			 'types': ['country', 'political']}],
		   'formatted_address': 'Adeline St, California, USA',
		   'geometry': {'bounds': {'northeast': {'lat': 37.8622232,
			  'lng': -122.2653887},
			 'southwest': {'lat': 37.794622, 'lng': -122.2994127}},
			'location': {'lat': 37.8284587, 'lng': -122.2793216},
			'location_type': 'GEOMETRIC_CENTER',
			'viewport': {'northeast': {'lat': 37.8622232, 'lng': -122.2653887},
			 'southwest': {'lat': 37.794622, 'lng': -122.2994127}}},
		   'place_id': 'ChIJXWhC4xN-hYARlA7hRTSW2ZA',
		   'types': ['route']}],
		'status': 'OK'
	}

	expected_lat = 37.8284587
	expected_long = -122.2793216

	returned_lat, returned_long = _extract_lat_long_from_response(request_json)

	assert returned_lat == expected_lat
	assert returned_long == expected_long