from thefuzz import process

def find_coordinates(parsed_addr, database):
    city_query = parsed_addr.get('city')
    street_query = parsed_addr.get('street')
    house_query = parsed_addr.get('house')

    if not city_query or not database:
        return None

    cities = list(database.keys())
    best_city, city_score = process.extractOne(city_query, cities)
    if city_score < 65:
        return None