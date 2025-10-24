"""
Точка входа в приложение.
"""

from src.api.hh_api import get_employers_data, get_vacancies, extract_salary
from src.db.db_creator import create_database, create_tables
from src.db.db_manager import DBManager
import psycopg2
from dotenv import load_dotenv
import os

# Загружаем переменные окружения
load_dotenv()

# Список ID интересных компаний (примеры)
EMPLOYER_IDS = [
    "3529",   # Сбер
    "87021",  # Тинькофф
    "1740",   # Яндекс
    "15478",  # VK
    "2324020", # Ozon
    "1122462", # Wildberries
    "78638",  # Avito
    "1455",   # МТС
    "1057",   # 2ГИС
    "1373",   # Альфа-Банк
]


def main():
    # 1. Создание БД
    create_database()

    # 2. Создание таблиц
    create_tables()

    # 3. Получение данных с hh.ru
    print("Получение данных с hh.ru...")
    employers = get_employers_data(EMPLOYER_IDS)
    all_vacancies = []

    for emp in employers:
        print(f"Загрузка вакансий компании: {emp['name']}")
        vacs = get_vacancies(emp["id"])
        for v in vacs:
            all_vacancies.append({
                "id": v["id"],
                "employer_id": emp["id"],
                "name": v["name"],
                "salary": extract_salary(v),
                "url": v["alternate_url"]
            })

    # 4. Запись в БД
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )
    cur = conn.cursor()

    # Очистка (на случай повторного запуска)
    cur.execute("DELETE FROM vacancies")
    cur.execute("DELETE FROM employers")

    # Вставка работодателей
    for emp in employers:
        cur.execute("""
            INSERT INTO employers (id, name, url, open_vacancies)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (id) DO NOTHING
        """, (emp["id"], emp["name"], emp["url"], emp["open_vacancies"]))

    # Вставка вакансий
    for vac in all_vacancies:
        cur.execute("""
            INSERT INTO vacancies (id, employer_id, name, salary, url)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (id) DO NOTHING
        """, (vac["id"], vac["employer_id"], vac["name"], vac["salary"], vac["url"]))

    conn.commit()
    cur.close()
    conn.close()
    print(f"Загружено {len(employers)} компаний и {len(all_vacancies)} вакансий.")

    # 5. Запуск интерфейса
    from src.utils.user_interface import interact_with_user
    interact_with_user()


if __name__ == "__main__":
    main()