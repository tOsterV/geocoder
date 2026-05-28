import requests

# Вставь сюда свои ключи из личного кабинета Dadata
API_KEY = "71347006b1fba12c367810715727131f259cd381"
SECRET_KEY = "3abd69d0a2aaae76123223f4774aa8a037a79607"


def find_coordinates(parsed_addr, user_original_input):
    """
    Ищет координаты через API Dadata. 
    Использует оригинальную строку ввода, так как Dadata сама внутри
    идеально парсит, исправляет опечатки и нормализует адрес.
    """
    if not user_original_input:
        return None

    url = "https://cleaner.dadata.ru/api/v1/clean/address"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Token {API_KEY}",
        "X-Secret": SECRET_KEY
    }

    # Отправляем запрос в виде списка (Дадата умеет пачками, но мы шлем по одному)
    data = [user_original_input]

    try:
        response = requests.post(url, headers=headers, json=data, timeout=5)

        if response.status_code == 200:
            result_list = response.json()
            if not result_list:
                return None

            info = result_list[0]

            # Проверяем, нашлись ли координаты (Dadata возвращает их в geo_lat и geo_lon)
            lat = info.get("geo_lat")
            lon = info.get("geo_lon")

            if not lat or not lon:
                return None

            # Собираем красивый эталонный адрес, который вернула Дадата
            # (например: "обл Свердловская, г Екатеринбург, пр-кт Ленина, д 26")
            full_address = info.get("result")

            return {
                "full_address": full_address,
                "lat": float(lat),
                "lon": float(lon)
            }
        else:
            print(f"\n[API ERROR] Код ошибки: {response.status_code}")
            return None

    except Exception as e:
        print(f"\n[API ERROR] Не удалось связаться с геокодером: {e}")
        return None