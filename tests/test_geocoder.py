import os
import json
import pytest
from unittest.mock import patch, MagicMock, ANY  # Добавили ANY для проверки аргументов

# Импортируем модули твоего проекта
from core.parser import clean_address
from core.storage import save_to_cache, check_cache
from core.search import find_coordinates


def test_clean_address_lowercasing_and_stripping():
    """Проверяем, что парсер приводит к нижнему регистру и убирает пробелы"""
    result = clean_address("  ЕКАТЕРИНБУРГ Ленина 26  ")
    assert result['city'] == 'екатеринбург'
    assert result['street'] == 'ленина'
    assert result['house'] == '26'


def test_clean_address_missing_house():
    """Проверяем парсинг строки, где указаны только город и улица"""
    result = clean_address("москва тверская")
    assert result['city'] == 'москва'
    assert result['street'] == 'тверская'
    assert result['house'] == ''


@patch('core.storage.CACHE_FILE', 'data/cache.json')
def test_cache_save_and_load():
    """Проверяем запись в кэш и моментальный поиск по нему"""
    test_input = "екб ленина 51"
    test_data = {
        "full_address": "г Екатеринбург, пр-кт Ленина, д 51",
        "lat": 56.8402,
        "lon": 60.6131
    }

    save_to_cache(test_input, test_data)

    cached = check_cache(test_input)
    assert cached is not None
    assert cached['full_address'] == "г Екатеринбург, пр-кт Ленина, д 51"
    assert cached['lat'] == 56.8402

@patch('core.search.requests.post')
def test_find_coordinates_success(mock_post):
    """Тестируем успешный ответ от API Dadata без реального похода в сеть"""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = [{
        "result": "обл Свердловская, г Екатеринбург, пр-кт Ленина, д 26",
        "geo_lat": "56.4724918",
        "geo_lon": "61.639545"
    }]
    mock_post.return_value = mock_response

    parsed_addr = {'city': 'екатеринбург', 'street': 'ленина', 'house': '26'}
    result = find_coordinates(parsed_addr, "екатеринбург ленина 26")

    assert result is not None
    assert result['full_address'] == "обл Свердловская, г Екатеринбург, пр-кт Ленина, д 26"
    assert result['lat'] == 56.4724918
    assert result['lon'] == 61.639545

    mock_post.assert_called_once_with(
        "https://cleaner.dadata.ru/api/v1/clean/address",
        headers=ANY,
        json=["екатеринбург ленина 26"],
        timeout=5
    )


@patch('core.search.requests.post')
def test_find_coordinates_not_found(mock_post):
    """Тестируем поведение программы, если API не нашло адрес"""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = [{
        "result": "неведомая дичь",
        "geo_lat": None,
        "geo_lon": None
    }]
    mock_post.return_value = mock_response

    parsed_addr = {'city': 'хз', 'street': 'где', 'house': '1'}
    result = find_coordinates(parsed_addr, "хз где 1")

    assert result is None


@patch('core.search.requests.post')
def test_find_coordinates_api_error(mock_post):
    """Тестируем устойчивость функции, если сервер API вернул ошибку (например, 500)"""
    mock_response = MagicMock()
    mock_response.status_code = 500
    mock_post.return_value = mock_response

    parsed_addr = {'city': 'екатеринбург', 'street': 'ленина', 'house': '26'}
    result = find_coordinates(parsed_addr, "екатеринбург ленина 26")

    assert result is None