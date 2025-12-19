import json
import os


def display_movies(movies: list[dict]) -> None:
    if not movies:
        print("Список фильмов пуст.")
        return
    for i, movie in enumerate(movies, 1):
        watched = "✓" if movie.get('watched', False) else " "
        title = movie.get('title', 'Без названия')
        year = movie.get('year', 'Не указан')
        print(f"{i}. [{watched}] {title} ({year})")

def load_movies(path) -> list[dict]:
    try:
        with open(path, 'r', encoding='utf-8') as movies_file:
            data = json.load(movies_file)
            return data
    except FileNotFoundError:
        print(f'Файл {path} не найден. Будет создан при сохранении.')
        return []
    except json.JSONDecodeError:
        print(f'Ошибка чтения файла {path}. Файл поврежден. Создан новый список.')
        return []
    except Exception as e:
        print(f'Ошибка загрузки файла: {e}')
        return []


def save_movies(path: str, movies: list[dict]) -> None:
    try:
        with open(path, 'w', encoding='utf-8') as movies_file:
            json.dump(movies, movies_file, ensure_ascii=False, indent=4)
        print(f"Данные сохранены в {path}")
    except Exception as e:
        print(f'Ошибка сохранения файла: {e}')


def add_movie(movies: list[dict], title: str, year: int) -> list[dict]:
    new_movie = {'title': title, 'year': year, 'watched': False}
    movies.append(new_movie)
    return movies


def mark_watched(movies: list[dict], movie_id: int) -> list[dict]:
    if 0 <= movie_id < len(movies):
        movies[movie_id]['watched'] = True
        print(f"Фильм '{movies[movie_id].get('title')}' отмечен как просмотренный.")
    else:
        print('Фильм с указанным номером не существует')
    return movies


def find_by_year(movies: list[dict], year: int) -> list[dict]:
    result = [m for m in movies if m.get('year') == year]
    return result