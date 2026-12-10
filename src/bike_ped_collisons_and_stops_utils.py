import requests
import os
import warnings
import pandas as pd
import json
from dotenv import load_dotenv
from pathlib import Path
from shapely.geometry import Point, shape

load_dotenv()
geocoding_key = os.getenv('GEOCODING_KEY')

def calculate_percentages_area(df, area, objects_col_name):
    area_df = df[df['Area'] == area]
    total_collisions = len(area_df)

    pedestrian_collisions_num = sum(area_df[objects_col_name].str.contains('Pedestrian'))
    bicycle_collisions_num = sum(area_df[objects_col_name].str.contains('Bicycle'))

    ped_collision_percent = (pedestrian_collisions_num / total_collisions) * 100
    bike_collision_percent = (bicycle_collisions_num / total_collisions) * 100

    return ped_collision_percent, bike_collision_percent


def load_area_polygons(geojson_path):
    """
    Load Berkeley area polygons from a GeoJSON file.

    Returns:
        dict: Mapping of area names to Shapely geometries.
    """
    with open(geojson_path, "r") as file:
        geojson = json.load(file)

    area_polygons = {}

    for feature in geojson["features"]:
        area_name = feature["properties"]["name"]
        polygon = shape(feature["geometry"])

        if polygon.is_empty or not polygon.is_valid:
            raise ValueError(f"Invalid polygon: {area_name}")

        area_polygons[area_name] = polygon

    return area_polygons


def lat_long_to_area(lat, long, area_polygons):
    """
    Determine which Berkeley area contains a geographic coordinate.

    Parameters:
        lat (float): Latitude.
        long (float): Longitude.
        area_polygons (dict): Mapping of area names to Shapely geometries.

    Returns:
        str | None: Area name if the point falls within an area;
                    None otherwise.
    """

    try:
        lat = float(lat)
        long = float(long)
    except (TypeError, ValueError):
        return None

    if not (-90 <= lat <= 90 and -180 <= long <= 180):
        return None

    point = Point(long, lat)

    for area_name, polygon in area_polygons.items():
        if polygon.covers(point):
            return area_name

    return None


def map_all_intersections_to_coords(intersections, lat_mapping, long_mapping):
    """
    Maps all intersections to geographic coordinates.

    Parameters:
        intersections (list[str]): list of intersections.
        lat_mapping (dict[str, int]): mapping of intersections to latitudes.
        long_mapping (dict[str, int]): mapping of intersections to longitudes.


    Returns:
        latitude_array (list[float]): list of latitude's of intersections.
		longitude_array (list[float]): list of longitude's of intersections.
    """
    latitude_array = []
    longitude_array = []
    for intersection in intersections:
        lat = lat_mapping[intersection]
        long = long_mapping[intersection]
        
        latitude_array.append(lat)
        longitude_array.append(long)
        
    return latitude_array, longitude_array
	
def create_intersection_coords_df(intersections):
	"""
	Create a DataFrame with latitude and longitude for each intersection.
	
	Parameter:
		intersections (list[str]): intersection of streets.
	
	Returns:
		common_intersections_coords_df: Dataframe with interesections, latitude and longitude.
		unreturned_intersections: List of intersections that were not returned.
	"""
	common_intersections_coords_df = pd.DataFrame(intersections)

	lats_array = []
	longs_array = []
	unreturned_intersections = []
	for intersection in intersections:
	    try:
	        lat, long = _intersection_names_to_geo_coords(intersection)
	        lats_array.append(lat)
	        longs_array.append(long)
	    except TypeError:
	        unreturned_intersections.append(intersection)
	
	## Remove unreturned intersections from the DataFrame
	for unreturned_intersection in unreturned_intersections:
	    contains_intersection = common_intersections_coords_df['Accident Location'] == unreturned_intersection
	    common_intersections_coords_df = common_intersections_coords_df[~contains_intersection]
	    
	common_intersections_coords_df['Latitude'] = lats_array
	common_intersections_coords_df['Longitude'] = longs_array
	return common_intersections_coords_df, unreturned_intersections

def _intersection_names_to_geo_coords(intersection):
	"""
	Extract latitude and longitude from intersections.
	
	Parameter:
		intersection (str): intersection of streets.
	
	Returns:
		lat: Latitude of intersection.
		long: Longitude of intersection.
	"""
	address = f'{intersection}, Berkeley, CA, USA'
	# Call google geocoding API
	url = f'https://maps.googleapis.com/maps/api/geocode/json?address={address}&key={geocoding_key}'
	response = requests.get(url)
	response_json = response.json()
	
	# Handle case where no results are returned
	if (response_json['status'] == 'ZERO_RESULTS'):
		print(f'No results returned for intersection: {intersection}')
		return None
	
	lat, long = _extract_lat_long_from_response(response)
	return lat, long

def _extract_lat_long_from_response(response):
	"""
	Helper functtion to extract latitude and longitude from geocode response.
	
	Parameter:
		intersection_names (str): street intersection names.
		
	Returns:
		lat: Latitude of Intersection.
		long: Longitude of Intersection.
	"""
	# Extract json
	response_json = response.json()
	
	# Extract latitude and longitude from json response
	results = response_json['results'][0]
	location = results['geometry']['location']
	lat = location['lat']
	long = location['lng']
	
	return lat, long
