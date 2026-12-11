from src.bike_ped_collisons_and_stops_utils import (
	_extract_lat_long_from_response
)

def test_create_intersection_coords_df():
	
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