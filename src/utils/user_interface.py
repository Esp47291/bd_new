"""
Интерфейс взаимодействия с пользователем.
"""

from src.db.db_manager import DBManager


def interact_with_user():
    """Основной цикл взаимодействия с пользователем."""
    db = DBManager()
    print("\nДобро пожаловать в систему поиска вакансий!\n")

    while True:
        print("Выберите действие:")
        print("1. Показать компании и количество вакансий")
        print("2. Показать все вакансии")
        print("3. Показать среднюю зарплату")
        print("4. Показать вакансии с зарплатой выше средней")
        print("5. Поиск вакансий по ключевому слову")
        print("0. Выход")

        choice = input("\nВаш выбор: ").strip()

        if choice == "1":
            data = db.get_companies_and_vacancies_count()
            print("\n--- Компании и количество вакансий ---")
            for company, count in data:
                print(f"{company}: {count} вакансий")
            print()

        elif choice == "2":
            data = db.get_all_vacancies()
            print("\n--- Все вакансии ---")
            for i, (comp, vac, sal, url) in enumerate(data, 1):
                salary_str = f"{sal} ₽" if sal else "Не указана"
                print(f"{i}. {vac} ({comp}) — {salary_str}\n   {url}")
            print()

        elif choice == "3":
            avg = db.get_avg_salary()
            print(f"\nСредняя зарплата: {avg:.2f} ₽\n")

        elif choice == "4":
            data = db.get_vacancies_with_higher_salary()
            print("\n--- Вакансии с зарплатой выше средней ---")
            for i, (comp, vac, sal, url) in enumerate(data, 1):
                print(f"{i}. {vac} ({comp}) — {sal} ₽\n   {url}")
            print()

        elif choice == "5":
            keyword = input("Введите ключевое слово: ").strip()
            if keyword:
                data = db.get_vacancies_with_keyword(keyword)
                if data:
                    print(f"\n--- Вакансии по запросу '{keyword}' ---")
                    for i, (comp, vac, sal, url) in enumerate(data, 1):
                        salary_str = f"{sal} ₽" if sal else "Не указана"
                        print(f"{i}. {vac} ({comp}) — {salary_str}\n   {url}")
                else:
                    print(f"\nПо запросу '{keyword}' ничего не найдено.\n")
            print()

        elif choice == "0":
            print("До свидания!")
            break

        else:
            print("Неверный выбор. Попробуйте снова.\n")