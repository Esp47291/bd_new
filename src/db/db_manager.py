"""
Класс DBManager для работы с базой данных.
"""

import psycopg2
from typing import List, Tuple, Optional
from dotenv import load_dotenv
import os

load_dotenv()


class DBManager:
    """Класс для взаимодействия с базой данных."""

    def __init__(self):
        self.conn = psycopg2.connect(
            host=os.getenv("DB_HOST"),
            database=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD")
        )

    def __del__(self):
        if hasattr(self, 'conn'):
            self.conn.close()

    def get_companies_and_vacancies_count(self) -> List[Tuple[str, int]]:
        """Получает список компаний и количество вакансий у каждой."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, COUNT(v.id)
                FROM employers e
                LEFT JOIN vacancies v ON e.id = v.employer_id
                GROUP BY e.name
                ORDER BY COUNT(v.id) DESC
            """)
            return cur.fetchall()

    def get_all_vacancies(self) -> List[Tuple[str, str, int, str]]:
        """Получает все вакансии с названием компании, вакансии, зарплатой и ссылкой."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, v.name, v.salary, v.url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.id
                ORDER BY v.salary DESC NULLS LAST
            """)
            return cur.fetchall()

    def get_avg_salary(self) -> float:
        """Получает среднюю зарплату по всем вакансиям."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT AVG(salary) FROM vacancies WHERE salary > 0")
            result = cur.fetchone()[0]
            return round(result, 2) if result else 0.0

    def get_vacancies_with_higher_salary(self) -> List[Tuple[str, str, int, str]]:
        """Получает вакансии с зарплатой выше средней."""
        avg = self.get_avg_salary()
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, v.name, v.salary, v.url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.id
                WHERE v.salary > %s
                ORDER BY v.salary DESC
            """, (avg,))
            return cur.fetchall()

    def get_vacancies_with_keyword(self, keyword: str) -> List[Tuple[str, str, int, str]]:
        """Получает вакансии, в названии которых есть ключевое слово."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, v.name, v.salary, v.url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.id
                WHERE LOWER(v.name) LIKE %s
                ORDER BY v.salary DESC NULLS LAST
            """, (f"%{keyword.lower()}%",))
            return cur.fetchall()