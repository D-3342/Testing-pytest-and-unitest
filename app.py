from logic import display_movies, load_movies, save_movies, add_movie, mark_watched, find_by_year

list_movies = "movies.json"

def main():
    movies = load_movies(list_movies)

    while True:
        print("\nКаталог фильмов")
        print("1. Показать все фильмы")
        print("2. Добавить фильм")
        print("3. Отметить фильм как просмотренный")
        print("4. Найти фильмы по году")
        print("0. Выход")

        choice = input("Выберите пункт: ")

        if choice == "1":
            display_movies(movies)

        elif choice == "2":
            title = input("Введите название фильма: ")
            if not title:
                print("Ошибка: название не может быть пустым!")
                continue

            try:
                year = int(input("Введите год фильма: "))
                if year < 1900 or year > 2100:
                    print("Ошибка: год должен быть между 1900 и 2100!")
                    continue

                movies = add_movie(movies, title, year)
                save_movies(list_movies, movies)
                print(f"Фильм '{title}' успешно добавлен.")
            except ValueError:
                print("Ошибка: год должен быть числом!")

        elif choice == "3":
            if not movies:
                print("Список фильмов пуст.")
                continue

            display_movies(movies)
            try:
                index = int(input("Введите номер фильма, который хотите отметить как просмотренный: ")) - 1
                if 0 <= index < len(movies):
                    movies = mark_watched(movies, index)
                    save_movies(list_movies, movies)
                    print("Фильм отмечен как просмотренный.")
                else:
                    print("Некорректный номер фильма.")
            except ValueError:
                print("Ошибка: введите число!")

        elif choice == "4":
            try:
                year = int(input("Введите год поиска: "))
                results = find_by_year(movies, year)
                if results:
                    print(f"\nФильмы за {year} год:")
                    display_movies(results)
                else:
                    print(f"Фильмов за {year} год не найдено.")
            except ValueError:
                print("Ошибка: год должен быть числом!")

        elif choice == "0":
            save_movies(list_movies, movies)
            print("До свидания!")
            break

        else:
            print("Неверный пункт меню.")

if __name__ == "__main__":
    main()
