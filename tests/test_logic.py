import json
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from logic import (
    display_movies,
    load_movies,
    save_movies,
    add_movie,
    mark_watched,
    find_by_year
)


def test_display_movies_empty(capsys):
    """Тест отображения пустого списка фильмов"""
    display_movies([])
    captured = capsys.readouterr()
    assert "Список фильмов пуст." in captured.out


def test_display_movies_with_data(capsys):
    """Тест отображения списка фильмов с данными"""
    movies = [
        {'title': 'Интерстеллар', 'year': 2014, 'watched': True},
        {'title': 'Начало', 'year': 2010, 'watched': False},
        {'title': 'Матрица', 'year': 1999, 'watched': True},
    ]

    display_movies(movies)
    captured = capsys.readouterr()
    output = captured.out

    assert "1. [✓] Интерстеллар (2014)" in output
    assert "2. [ ] Начало (2010)" in output
    assert "3. [✓] Матрица (1999)" in output


def test_display_movies_missing_fields(capsys):
    """Тест отображения фильмов с отсутствующими полями"""
    movies = [
        {'title': 'Фильм без года'},
        {'year': 2020},
        {},
        {'title': 'Полный фильм', 'year': 2021, 'watched': True},
    ]

    display_movies(movies)
    captured = capsys.readouterr()
    output = captured.out

    assert "1. [ ] Фильм без года (Не указан)" in output
    assert "2. [ ] Без названия (2020)" in output
    assert "3. [ ] Без названия (Не указан)" in output
    assert "4. [✓] Полный фильм (2021)" in output


def test_load_movies_success():
    """Тест успешной загрузки фильмов из файла"""
    movies_data = [
        {'title': 'Film 1', 'year': 2020, 'watched': True},
        {'title': 'Film 2', 'year': 2021, 'watched': False},
    ]

    # Создаем временный файл с данными (без русских символов для простоты)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', encoding='utf-8', delete=False) as f:
        json.dump(movies_data, f, ensure_ascii=False, indent=4)
        temp_path = f.name

    try:
        result = load_movies(temp_path)
        assert result == movies_data
    finally:
        Path(temp_path).unlink(missing_ok=True)


def test_load_movies_success_russian():
    """Тест успешной загрузки фильмов с русскими символами"""
    movies_data = [
        {'title': 'Тестовый фильм', 'year': 2020, 'watched': True},
    ]

    # Явно указываем кодировку при создании файла
    temp_fd, temp_path = tempfile.mkstemp(suffix='.json')
    os.close(temp_fd)  # Закрываем файловый дескриптор

    try:
        with open(temp_path, 'w', encoding='utf-8') as f:
            json.dump(movies_data, f, ensure_ascii=False, indent=4)

        result = load_movies(temp_path)
        assert result == movies_data
    finally:
        Path(temp_path).unlink(missing_ok=True)


def test_load_movies_file_not_found(capsys):
    """Тест загрузки из несуществующего файла"""
    result = load_movies('non_existent_file.json')
    captured = capsys.readouterr()

    assert result == []
    assert "не найден" in captured.out


def test_load_movies_invalid_json(capsys):
    """Тест загрузки файла с невалидным JSON"""
    # Создаем временный файл с невалидным JSON (используем латинские символы)
    temp_fd, temp_path = tempfile.mkstemp(suffix='.json')
    os.close(temp_fd)

    try:
        with open(temp_path, 'w', encoding='utf-8') as f:
            f.write('{invalid json}')

        result = load_movies(temp_path)
        captured = capsys.readouterr()

        assert result == []
        assert "Ошибка чтения файла" in captured.out
        assert "Файл поврежден" in captured.out
    finally:
        Path(temp_path).unlink(missing_ok=True)


def test_load_movies_empty_file():
    """Тест загрузки пустого файла"""
    temp_fd, temp_path = tempfile.mkstemp(suffix='.json')
    os.close(temp_fd)

    try:
        with open(temp_path, 'w', encoding='utf-8') as f:
            f.write('[]')

        result = load_movies(temp_path)
        assert result == []
    finally:
        Path(temp_path).unlink(missing_ok=True)


def test_load_movies_general_exception(capsys):
    """Тест обработки общего исключения при загрузке"""
    with patch('builtins.open', side_effect=Exception("Test error")):
        result = load_movies('any_file.json')
        captured = capsys.readouterr()

        assert result == []
        assert "Ошибка загрузки файла: Test error" in captured.out


def test_save_movies_success(capsys):
    """Тест успешного сохранения фильмов"""
    movies = [
        {'title': 'Test Film', 'year': 2020, 'watched': True},
        {'title': 'Another Film', 'year': 2021, 'watched': False},
    ]

    # Создаем временный файл
    temp_fd, temp_path = tempfile.mkstemp(suffix='.json')
    os.close(temp_fd)

    try:
        save_movies(temp_path, movies)
        captured = capsys.readouterr()

        # Проверяем вывод
        assert "Данные сохранены" in captured.out

        # Проверяем, что файл был записан корректно
        with open(temp_path, 'r', encoding='utf-8') as f:
            saved_data = json.load(f)

        assert saved_data == movies
    finally:
        Path(temp_path).unlink(missing_ok=True)


def test_save_movies_exception(capsys):
    """Тест обработки исключения при сохранении"""
    with patch('builtins.open', side_effect=Exception("Write error")):
        save_movies('any_file.json', [])
        captured = capsys.readouterr()

        assert "Ошибка сохранения файла: Write error" in captured.out


def test_add_movie_to_empty_list():
    """Тест добавления фильма в пустой список"""
    movies = []
    result = add_movie(movies, 'Новый фильм', 2023)

    assert len(result) == 1
    assert result[0]['title'] == 'Новый фильм'
    assert result[0]['year'] == 2023
    assert result[0]['watched'] == False
    assert movies == result


def test_add_movie_to_existing_list():
    """Тест добавления фильма в существующий список"""
    movies = [
        {'title': 'Фильм 1', 'year': 2020, 'watched': True},
    ]

    original_length = len(movies)
    result = add_movie(movies, 'Фильм 2', 2021)

    assert len(result) == original_length + 1
    assert result[-1]['title'] == 'Фильм 2'
    assert result[-1]['year'] == 2021
    assert result[-1]['watched'] == False
    assert movies == result


def test_mark_watched_valid_id(capsys):
    """Тест отметки просмотренного фильма с валидным ID"""
    movies = [
        {'title': 'Фильм 1', 'year': 2020, 'watched': False},
        {'title': 'Фильм 2', 'year': 2021, 'watched': False},
    ]

    result = mark_watched(movies, 0)
    captured = capsys.readouterr()

    assert result[0]['watched'] == True
    assert result[1]['watched'] == False
    assert "отмечен как просмотренный" in captured.out
    assert movies == result


def test_mark_watched_invalid_id_negative(capsys):
    """Тест с отрицательным ID"""
    movies = [
        {'title': 'Фильм 1', 'year': 2020, 'watched': False},
    ]

    result = mark_watched(movies, -1)
    captured = capsys.readouterr()

    assert result[0]['watched'] == False
    assert "не существует" in captured.out


def test_mark_watched_invalid_id_too_large(capsys):
    """Тест с ID больше размера списка"""
    movies = [
        {'title': 'Фильм 1', 'year': 2020, 'watched': False},
    ]

    result = mark_watched(movies, 5)
    captured = capsys.readouterr()

    assert result[0]['watched'] == False
    assert "не существует" in captured.out


def test_mark_watched_already_watched(capsys):
    """Тест отметки уже просмотренного фильма"""
    movies = [
        {'title': 'Фильм 1', 'year': 2020, 'watched': True},
    ]

    result = mark_watched(movies, 0)
    captured = capsys.readouterr()

    assert result[0]['watched'] == True
    assert "отмечен как просмотренный" in captured.out


def test_mark_watched_missing_title(capsys):
    """Тест отметки фильма без названия"""
    movies = [
        {'year': 2020, 'watched': False},
    ]

    result = mark_watched(movies, 0)
    captured = capsys.readouterr()

    assert result[0]['watched'] == True
    assert "'None'" in captured.out or "''" in captured.out


def test_find_by_year_existing():
    """Тест поиска по существующему году"""
    movies = [
        {'title': 'Фильм 1', 'year': 2020, 'watched': True},
        {'title': 'Фильм 2', 'year': 2021, 'watched': False},
        {'title': 'Фильм 3', 'year': 2020, 'watched': True},
    ]

    result = find_by_year(movies, 2020)

    assert len(result) == 2
    assert all(movie['year'] == 2020 for movie in result)
    assert result[0]['title'] == 'Фильм 1'
    assert result[1]['title'] == 'Фильм 3'


def test_find_by_year_non_existing():
    """Тест поиска по несуществующему году"""
    movies = [
        {'title': 'Фильм 1', 'year': 2020, 'watched': True},
        {'title': 'Фильм 2', 'year': 2021, 'watched': False},
    ]

    result = find_by_year(movies, 1990)

    assert len(result) == 0
    assert result == []


def test_find_by_year_empty_list():
    """Тест поиска в пустом списке"""
    result = find_by_year([], 2020)

    assert len(result) == 0
    assert result == []


def test_find_by_year_partial_missing_year():
    """Тест поиска когда у некоторых фильмов нет года"""
    movies = [
        {'title': 'Фильм 1', 'year': 2020},
        {'title': 'Фильм 2'},
        {'title': 'Фильм 3', 'year': 2020},
    ]

    result = find_by_year(movies, 2020)

    assert len(result) == 2
    assert all(movie.get('year') == 2020 for movie in result)


def test_find_by_year_multiple_years():
    """Тест поиска с разными годами"""
    movies = [
        {'title': 'Фильм 1', 'year': 2019},
        {'title': 'Фильм 2', 'year': 2020},
        {'title': 'Фильм 3', 'year': 2020},
        {'title': 'Фильм 4', 'year': 2021},
        {'title': 'Фильм 5', 'year': 2020},
    ]

    result_2020 = find_by_year(movies, 2020)
    result_2019 = find_by_year(movies, 2019)
    result_2021 = find_by_year(movies, 2021)
    result_1999 = find_by_year(movies, 1999)

    assert len(result_2020) == 3
    assert len(result_2019) == 1
    assert len(result_2021) == 1
    assert len(result_1999) == 0