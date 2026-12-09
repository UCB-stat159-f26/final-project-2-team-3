import requests
import os
from dotenv import load_dotenv

load_dotenv()
geocoding_key = os.getenv('GEOCODING_KEY')

def intersection_names_to_geo_coords(intersection_names):
	"""
    Extract latitude and longitude from intersection of street names.

    Parameter:
        intersection_names (str): street intersection names.

    Returns:
        lat: Latitude of Intersection.
		long: Longitude of Intersection.
    """
	
	# Call google geocoding API
	url = f'https://maps.googleapis.com/maps/api/geocode/json?address={street_names}&key={geocoding_key}'
	respone = requests.get(url)
	response_json = respone.json()

_extract_lat_long_from_response(response)
	return lat, long

def _extract_lat_long_from_response(response)
	"""
    Helper functtion to extract latitude and longitude from geocode response.

    Parameter:
        intersection_names (str): street intersection names.

    Returns:
        lat: Latitude of Intersection.
		long: Longitude of Intersection.
    """
	# Extract json
	response_json = respone.json()

	# Extract latitude and longitude from json response
	results = response_json['results'][0]
	location = results['geometry']['location']
	lat = location['lat']
	long = location['lng']

	return lat, long
	
