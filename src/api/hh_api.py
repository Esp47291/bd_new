"""
Модуль для взаимодействия с API hh.ru.
"""

import requests
from typing import List, Dict, Any


def get_employers_data(employer_ids: List[str]) -> List[Dict[str, Any]]:
    """
    Получает данные о работодателях по их ID.

    :param employer_ids: Список ID работодателей.
    :return: Список словарей с данными о компаниях.
    """
    employers = []
    for emp_id in employer_ids:
        url = f"https://api.hh.ru/employers/{emp_id}"
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            employers.append({
                "id": data["id"],
                "name": data["name"],
                "url": data["site_url"],
                "open_vacancies": data["open_vacancies"]
            })
        else:
            print(f"Не удалось получить данные для работодателя {emp_id}")
    return employers


def get_vacancies(emp_id: str) -> List[Dict[str, Any]]:
    """
    Получает вакансии компании по её ID.

    :param emp_id: ID работодателя.
    :return: Список вакансий.
    """
    vacancies = []
    page = 0
    while True:
        url = "https://api.hh.ru/vacancies"
        params = {
            "employer_id": emp_id,
            "page": page,
            "per_page": 100  # максимум 100
        }
        response = requests.get(url, params=params)
        if response.status_code != 200:
            break
        data = response.json()
        items = data.get("items", [])
        if not items:
            break
        vacancies.extend(items)
        page += 1
        if page >= data.get("pages", 1):
            break
    return vacancies


def extract_salary(vacancy: Dict[str, Any]) -> int:
    """
    Извлекает зарплату из вакансии (среднее между from и to, или одно из значений).

    :param vacancy: Словарь с данными вакансии.
    :return: Средняя зарплата или 0, если не указана.
    """
    salary = vacancy.get("salary")
    if not salary:
        return 0
    s_from = salary.get("from") or 0
    s_to = salary.get("to") or 0
    if s_from and s_to:
        return (s_from + s_to) // 2
    return s_from or s_to