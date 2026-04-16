import sysn
from core.parser import clean_address
from core.storage import load_data, save_to_cache, check_cache
from core.search import find_coordinates

def main():
    print('Geocoder Russia')
    print('Input address (or 'exit'')

    database = load_data('/data/addresses.json')

    while True:
        user_input = input('\nAddress: ')
        if user_input.lower() in ['exit', 'выход', 'q']:
            break

        cached_result = check_cache(user_input)
        if cached_result:
            print(f"[КЭШ] Found: {cached_result['full_address']}")
            print(f"Coordinates: {cached_result['lat']}, {cached_result['lon']}")
            continue

        parsed_addr = clean_address(user_input)
        result = find_coordinates(parsed_addr, user_input)

        if result:
            print(f"Found: {result['full_address']}")
            print(f"Coordinates: {result['lat']}, {result['lon']}")
            save_to_cache(user_input, result)
        else: print("Error: address not found. Try again.")

if __name__ = '__main__':
    main()