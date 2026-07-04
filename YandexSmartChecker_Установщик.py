#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Установщик Yandex Smart Checker.
Создаёт папку программы в выбранном пользователем месте,
кладёт туда сам скрипт, results.txt, instructions.txt и
ЗАПУСК.bat для запуска в один клик.
"""

import os
import sys
import queue
import subprocess
import threading
import tkinter as tk
from tkinter import filedialog, messagebox

APP_NAME = "YandexSmartChecker"

CHECKER_SCRIPT = r'''import requests
import json
import os
import re
import sys
import shutil
import time
from typing import Optional, Dict, List
from datetime import datetime, timedelta

class YandexWordstat:
    def __init__(self):
        # Определяем пути
        self.desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
        self.app_folder = os.path.dirname(os.path.abspath(__file__))
        self.cookies_file = os.path.join(self.app_folder, "yandex_cookies.txt")
        self.results_file = os.path.join(self.app_folder, "results.txt")
        self.instructions_file = os.path.join(self.app_folder, "instructions.txt")
        self.settings_file = os.path.join(self.app_folder, "settings.txt")

        self.cookies = {}
        self.session = requests.Session()
        self.base_url = "https://wordstat.yandex.ru"
        self.api_url = "https://wordstat.yandex.ru/wordstat/api/search"

        # Настройки по умолчанию
        self.settings = {
            'period': 'month',
            'region': 'all',
            'region_name': 'Весь мир',
            'results_mode': 'clear'  # 'clear' - очищать results.txt при запуске, 'keep' - сохранять историю
        }

        # Таблица транслитерации
        self.translit_map = {
            'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'yo',
            'ж': 'zh', 'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm',
            'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u',
            'ф': 'f', 'х': 'h', 'ц': 'ts', 'ч': 'ch', 'ш': 'sh', 'щ': 'sch',
            'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya',
            'А': 'a', 'Б': 'b', 'В': 'v', 'Г': 'g', 'Д': 'd', 'Е': 'e', 'Ё': 'yo',
            'Ж': 'zh', 'З': 'z', 'И': 'i', 'Й': 'y', 'К': 'k', 'Л': 'l', 'М': 'm',
            'Н': 'n', 'О': 'o', 'П': 'p', 'Р': 'r', 'С': 's', 'Т': 't', 'У': 'u',
            'Ф': 'f', 'Х': 'h', 'Ц': 'ts', 'Ч': 'ch', 'Ш': 'sh', 'Щ': 'sch',
            'Ъ': '', 'Ы': 'y', 'Ь': '', 'Э': 'e', 'Ю': 'yu', 'Я': 'ya'
        }

        self.load_settings()

        if self.settings['results_mode'] == 'keep':
            self.mark_new_run()
        else:
            self.clear_results_file()

    def load_settings(self):
        """Загружает сохранённые настройки (пока только режим results_mode)."""
        if not os.path.exists(self.settings_file):
            return
        try:
            with open(self.settings_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if '=' in line:
                        key, value = line.split('=', 1)
                        key = key.strip()
                        value = value.strip()
                        if key == 'results_mode' and value in ('clear', 'keep'):
                            self.settings['results_mode'] = value
        except Exception:
            pass

    def save_settings(self):
        try:
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                f.write("results_mode=" + self.settings['results_mode'] + "\n")
        except Exception as e:
            print("[-] Ошибка сохранения настроек: " + str(e))

    def toggle_results_mode(self):
        print("\n" + "=" * 50)
        print("РЕЖИМ ФАЙЛА РЕЗУЛЬТАТОВ")
        print("=" * 50)
        print("1. Очищать results.txt при каждом запуске программы (по умолчанию)")
        print("2. Сохранять историю - не очищать, дописывать новые результаты")
        print("\nТекущий режим: " + ("сохранять историю" if self.settings['results_mode'] == 'keep' else "очищать при запуске"))

        choice = input("\nВыберите режим (1-2): ").strip().lower()

        if choice in ('1', 'очищать', 'clear'):
            self.settings['results_mode'] = 'clear'
            print("[+] Установлен режим: очищать results.txt при каждом запуске")
        elif choice in ('2', 'сохранять', 'keep'):
            self.settings['results_mode'] = 'keep'
            print("[+] Установлен режим: сохранять историю (results.txt больше не будет очищаться)")
        else:
            print("[-] Неверный выбор. Режим не изменён")
            return

        self.save_settings()

    def mark_new_run(self):
        """Дописывает разделитель нового запуска, не удаляя предыдущие результаты."""
        try:
            with open(self.results_file, 'a', encoding='utf-8') as f:
                f.write("\n" + "=" * 50 + "\n")
                f.write("Дата запуска: " + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + "\n")
                f.write("=" * 50 + "\n")
        except Exception as e:
            print("[-] Ошибка записи в файл результатов: " + str(e))

    def clear_results_file(self):
        try:
            with open(self.results_file, 'w', encoding='utf-8') as f:
                f.write("Дата запуска: " + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + "\n")
                f.write("=" * 50 + "\n")
        except Exception as e:
            print("[-] Ошибка очистки файла результатов: " + str(e))

    def transliterate(self, text: str) -> str:
        result = []
        for char in text:
            if char in self.translit_map:
                result.append(self.translit_map[char])
            elif char == ' ':
                result.append('-')
            elif char.isalnum() or char == '-':
                result.append(char)
            else:
                result.append('-')

        transliterated = ''.join(result)
        transliterated = re.sub(r'-+', '-', transliterated)
        transliterated = transliterated.strip('-')

        return transliterated.lower()

    def load_cookies_from_file(self) -> bool:
        if not os.path.exists(self.cookies_file):
            return False

        try:
            with open(self.cookies_file, 'r', encoding='utf-8') as f:
                content = f.read().strip()

            if not content:
                return False

            cookies_dict = {}
            for item in content.split(';'):
                if '=' in item:
                    key, value = item.strip().split('=', 1)
                    cookies_dict[key.strip()] = value.strip()

            if cookies_dict:
                self.cookies = cookies_dict
                return True
            return False

        except Exception as e:
            print("[-] Ошибка чтения файла cookies: " + str(e))
            return False

    def save_cookies_to_file(self):
        try:
            cookie_string = '; '.join([k + "=" + v for k, v in self.cookies.items()])
            with open(self.cookies_file, 'w', encoding='utf-8') as f:
                f.write(cookie_string)
            print("[+] Cookies сохранены в файл: " + self.cookies_file)
            return True
        except Exception as e:
            print("[-] Ошибка сохранения cookies: " + str(e))
            return False

    def set_cookies_simple(self):
        print("\n" + "=" * 50)
        print("ВВОД COOKIES")
        print("=" * 50)
        print("Нужны два параметра из cookies:")
        print("1. Session_id")
        print("2. yandexuid")
        print("=" * 50)

        session_id = input("Session_id: ").strip()
        yandexuid = input("yandexuid: ").strip()

        if not session_id or not yandexuid:
            print("[-] Оба параметра обязательны")
            return False

        self.cookies = {
            'Session_id': session_id,
            'yandexuid': yandexuid
        }

        self.save_cookies_to_file()
        print("[+] Cookies установлены")
        print("[*] Проверяю авторизацию...")

        if self.check_auth():
            print("[+] Авторизация успешна")
            return True
        else:
            print("[-] Авторизация не пройдена. Проверьте правильность данных")
            return False

    def check_auth(self) -> bool:
        if not self.cookies:
            return False

        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'text/html,application/xhtml+xml',
                'Accept-Language': 'ru-RU,ru;q=0.9',
            }

            response = self.session.get(
                self.base_url,
                cookies=self.cookies,
                headers=headers,
                timeout=10,
                allow_redirects=False
            )

            if response.status_code == 200 and 'passport.yandex.ru' not in response.headers.get('Location', ''):
                return True
            return False

        except Exception:
            return False

    def set_period(self):
        print("\n" + "=" * 50)
        print("ВЫБОР ПЕРИОДА")
        print("=" * 50)
        print("Доступные периоды:")
        print("1. Месяц (month)")
        print("2. Неделя (week)")
        print("3. Год (year)")
        print("\nТекущий период: " + self.settings['period'])

        choice = input("\nВыберите период (1-3) или введите название: ").strip().lower()

        period_map = {
            '1': 'month', 'month': 'month', 'месяц': 'month',
            '2': 'week', 'week': 'week', 'неделя': 'week', 'неделю': 'week',
            '3': 'year', 'year': 'year', 'год': 'year'
        }

        if choice in period_map:
            self.settings['period'] = period_map[choice]
            print("[+] Установлен период: " + self.settings['period'])
        else:
            print("[-] Неверный выбор. Остался период: " + self.settings['period'])

    def set_region(self):
        print("\n" + "=" * 50)
        print("ВЫБОР РЕГИОНА")
        print("=" * 50)
        print("Доступные регионы:")
        print("1. Весь мир (all)")
        print("2. Россия (225)")
        print("3. Москва (213)")
        print("4. Санкт-Петербург (2)")
        print("5. Украина (187)")
        print("6. Беларусь (149)")
        print("7. Казахстан (159)")
        print("\nТекущий регион: " + self.settings['region_name'])

        region_choice = input("\nВыберите регион (1-7) или введите название: ").strip().lower()

        region_map = {
            '1': ('all', 'Весь мир'),
            'all': ('all', 'Весь мир'), 'мир': ('all', 'Весь мир'), 'весь мир': ('all', 'Весь мир'),
            '2': ('225', 'Россия'),
            'россия': ('225', 'Россия'), 'russia': ('225', 'Россия'),
            '3': ('213', 'Москва'),
            'москва': ('213', 'Москва'), 'moscow': ('213', 'Москва'),
            '4': ('2', 'Санкт-Петербург'),
            'спб': ('2', 'Санкт-Петербург'), 'питер': ('2', 'Санкт-Петербург'), 'санкт-петербург': ('2', 'Санкт-Петербург'),
            '5': ('187', 'Украина'),
            'украина': ('187', 'Украина'), 'ukraine': ('187', 'Украина'),
            '6': ('149', 'Беларусь'),
            'беларусь': ('149', 'Беларусь'), 'белоруссия': ('149', 'Беларусь'),
            '7': ('159', 'Казахстан'),
            'казахстан': ('159', 'Казахстан')
        }

        if region_choice in region_map:
            self.settings['region'], self.settings['region_name'] = region_map[region_choice]
            print("[+] Установлен регион: " + self.settings['region_name'])
        else:
            print("[-] Неверный выбор. Остался регион: " + self.settings['region_name'])

    def _date_range_for_period(self):
        """Считает startDate/endDate под текущий период относительно сегодняшней даты."""
        today = datetime.now()
        period = self.settings['period']
        if period == 'week':
            start = today - timedelta(weeks=1)
        elif period == 'year':
            start = today - timedelta(days=365)
        else:
            start = today - timedelta(days=30)
        return start.strftime('%d.%m.%Y'), today.strftime('%d.%m.%Y')

    def get_wordstat_data(self, word: str) -> Optional[Dict]:
        if not self.cookies:
            print("[-] Не установлены cookies. Используйте /set")
            return None

        if not self.check_auth():
            print("[-] Ошибка авторизации. Обновите cookies: /set")
            return None

        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                              '(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36',
                'Content-Type': 'application/json',
                'Accept': 'application/json, text/javascript, */*; q=0.01',
                'Accept-Language': 'ru,en;q=0.9',
                'Referer': 'https://wordstat.yandex.ru/',
                'Origin': 'https://wordstat.yandex.ru',
                'X-Requested-With': 'XMLHttpRequest',
                'sec-ch-ua': '"Chromium";v="126", "Google Chrome";v="126", "Not.A/Brand";v="24"',
                'sec-ch-ua-mobile': '?0',
                'sec-ch-ua-platform': '"Windows"',
                'Sec-Fetch-Site': 'same-origin',
                'Sec-Fetch-Mode': 'cors',
                'Sec-Fetch-Dest': 'empty',
            }

            start_date, end_date = self._date_range_for_period()

            payload = {
                "currentDevice": "desktop,phone,tablet",
                "currentGraphType": self.settings['period'],
                "currentMapType": "all",
                "dbname": "rus",
                "period": self.settings['period'],
                "filters": {
                    "region": self.settings['region'],
                    "tableType": "popular"
                },
                "searchValue": word,
                "startDate": start_date,
                "endDate": end_date,
            }

            response = self.session.post(
                self.api_url,
                json=payload,
                cookies=self.cookies,
                headers=headers,
                timeout=15
            )

            if response.status_code == 200:
                try:
                    result = response.json()
                    return self.parse_wordstat_response(result, word)
                except json.JSONDecodeError:
                    print("[-] Ошибка: некорректный ответ сервера")
                    return None
            elif response.status_code in (401, 403):
                print("[-] Доступ запрещен. Cookies устарели")
                return None
            else:
                print("[-] Ошибка запроса: HTTP " + str(response.status_code))
                # Показываем реальный текст ошибки от Яндекса - без этого
                # невозможно понять, что именно не понравилось серверу.
                try:
                    error_body = response.text.strip()
                    if error_body:
                        print("    Ответ сервера: " + error_body[:500])
                except Exception:
                    pass
                return None

        except requests.exceptions.Timeout:
            print("[-] Превышено время ожидания")
            return None
        except Exception as e:
            print("[-] Ошибка: " + str(e))
            return None

    def parse_wordstat_response(self, data: Dict, word: str) -> Dict:
        result = {
            'word': word,
            'total_shows': 0,
            'error': None
        }

        try:
            total = data.get("totalValue")
            if total is not None:
                result['total_shows'] = int(total)
                return result

            timeseries = data.get("graph", {}).get("images", {}).get("timeSeries", {})
            raw_values = timeseries.get("rawValues", [])
            if raw_values:
                last = raw_values[-1].get("absoluteValue", "0")
                result['total_shows'] = int(last.replace("\u00a0", "").replace(" ", ""))

        except Exception as e:
            result['error'] = "Ошибка парсинга: " + str(e)

        return result

    def batch_check(self, queries: List[str], threshold: int):
        print("\n" + "=" * 60)
        print("ПАКЕТНАЯ ПРОВЕРКА")
        print("=" * 60)
        print("Запросов: " + str(len(queries)))
        print("Порог: >= " + format(threshold, ",") + " показов")
        print("Период: " + self.settings['period'])
        print("Регион: " + self.settings['region_name'])
        print("=" * 60 + "\n")

        valid_results = []

        for i, query in enumerate(queries, 1):
            print("[" + str(i) + "/" + str(len(queries)) + "] Проверка: '" + query + "'...", end=" ")

            data = self.get_wordstat_data(query)

            if data and data['total_shows'] > 0:
                shows = data['total_shows']
                if shows >= threshold:
                    print("OK - " + format(shows, ",") + " показов")
                    valid_results.append((query, shows))
                else:
                    print("NO - " + format(shows, ",") + " показов (ниже порога)")
            else:
                print("ОШИБКА")

            # небольшая пауза между запросами, чтобы не словить бан/капчу
            if i < len(queries):
                time.sleep(0.7)

        self.save_valid_results(valid_results, threshold)

        print("\n" + "=" * 60)
        print("ИТОГИ ПРОВЕРКИ")
        print("=" * 60)

        if valid_results:
            print("\nНайдено запросов выше порога: " + str(len(valid_results)))
            print("-" * 40)
            for query, shows in sorted(valid_results, key=lambda x: -x[1]):
                translit = self.transliterate(query)
                print("  " + translit.ljust(30) + format(shows, ",").rjust(12) + " показов")
        else:
            print("\nНет запросов, соответствующих порогу")

        print("\nВсего проверено: " + str(len(queries)))
        print("Результаты сохранены в: " + self.results_file)

    def save_valid_results(self, valid_results: List[tuple], threshold: int):
        with open(self.results_file, 'a', encoding='utf-8') as f:
            if valid_results:
                for query, shows in sorted(valid_results, key=lambda x: -x[1]):
                    translit = self.transliterate(query)
                    f.write(translit.ljust(30) + format(shows, ",").rjust(12) + " показов\n")
            else:
                f.write("Нет запросов выше порога\n")
            f.write("\n")

    def display_results(self, data: Dict):
        if not data:
            return

        print("\n" + "=" * 50)
        print("Результаты: " + data['word'])
        print("=" * 50)

        if data['total_shows'] > 0:
            print("Показов: " + format(data['total_shows'], ","))
            print("Период: " + self.settings['period'])
            print("Регион: " + self.settings['region_name'])
        elif data.get('error'):
            print("Ошибка: " + data['error'])
        else:
            print("Не удалось определить количество показов")

        print("=" * 50 + "\n")


def show_help():
    print("""
==========================================
ЯНДЕКС ВОРДСТАТ ЧЕКЕР
==========================================
/set    - ввести cookies
/s      - пакетная проверка запросов
/t      - выбор периода (месяц/неделя/год)
/g      - выбор региона (страна/город)
/r      - очищать results.txt при запуске или сохранять историю
/help   - это сообщение
/exit   - выход
==========================================
Просто введите слово для проверки
==========================================
""")


def main():
    checker = YandexWordstat()

    os.system('cls' if os.name == 'nt' else 'clear')
    print("=" * 50)
    print("ЯНДЕКС ВОРДСТАТ ЧЕКЕР v11.0")
    print("=" * 50)
    print("Папка: " + checker.app_folder)
    print("Файл результатов очищен: " + checker.results_file)

    if os.path.exists(checker.cookies_file):
        print("\nНайден файл cookies: " + checker.cookies_file)
        use_saved = input("Использовать сохраненные cookies? (y/n): ").strip().lower()

        if use_saved in ('y', 'yes', 'да', 'д', ''):
            if checker.load_cookies_from_file():
                print("Загружено cookies: " + str(len(checker.cookies)) + " шт.")
                if checker.check_auth():
                    print("Авторизация успешна")
                else:
                    print("Cookies устарели. Обновите: /set")
            else:
                print("Не удалось загрузить cookies")
        else:
            print("\nВведите cookies командой /set")
    else:
        print("\nФайл cookies не найден. Введите /set")

    print("\nТекущие настройки:")
    print("  Период: " + checker.settings['period'])
    print("  Регион: " + checker.settings['region_name'])
    print("\nДля справки: /help")
    print("Инструкция: instructions.txt в папке программы\n")

    while True:
        try:
            command = input("WordStat> ").strip()

            if not command:
                continue

            if command.startswith('/'):
                parts = command.split(maxsplit=1)
                cmd = parts[0].lower()
                arg = parts[1] if len(parts) > 1 else ""

                if cmd == '/exit':
                    print("Выход")
                    break
                elif cmd == '/help':
                    show_help()
                elif cmd == '/set':
                    checker.set_cookies_simple()
                elif cmd == '/t':
                    checker.set_period()
                    print("\nТекущий период: " + checker.settings['period'])
                elif cmd == '/g':
                    checker.set_region()
                    print("\nТекущий регион: " + checker.settings['region_name'])
                elif cmd == '/r':
                    checker.toggle_results_mode()
                elif cmd == '/s':
                    if not arg:
                        print("\nВведите запросы через запятую:")
                        print("Пример: дача, двери, окна пластиковые")
                        arg = input("Запросы: ").strip()

                    if arg:
                        queries = [q.strip() for q in arg.split(',') if q.strip()]
                        if queries:
                            print("\nПолучено запросов: " + str(len(queries)))
                            threshold_input = input("Минимальный порог показов [2500]: ").strip()
                            try:
                                threshold = int(threshold_input) if threshold_input else 2500
                            except ValueError:
                                print("[-] Введено не число, использую порог по умолчанию: 2500")
                                threshold = 2500
                            checker.batch_check(queries, threshold)
                        else:
                            print("[-] Не найдено запросов")
                    else:
                        print("[-] Запросы не введены")
                else:
                    print("Неизвестная команда: " + cmd)
                    print("Используйте /help для списка команд")
            else:
                data = checker.get_wordstat_data(command)
                if data:
                    checker.display_results(data)

        except KeyboardInterrupt:
            print("\nДля выхода используйте /exit")
        except Exception as e:
            print("Ошибка: " + str(e))


if __name__ == "__main__":
    main()
'''

INSTRUCTIONS_TEXT = r"""==================================================
YANDEX SMART CHECKER — КРАТКАЯ ИНСТРУКЦИЯ
==================================================

ЧТО ДЕЛАЕТ ПРОГРАММА
--------------------------------------------------
Проверяет, сколько раз в месяц люди ищут в Яндексе указанные
вами слова и фразы. Слова, у которых показов больше заданного
порога, сохраняются в файл results.txt.

==================================================
УСТАНОВКА
==================================================
1. Дважды кликните по файлу "УСТАНОВИТЬ.bat".
2. Если появится предупреждение Windows ("Windows защитила ваш
   компьютер") — нажмите "Подробнее" -> "Выполнить в любом случае".
3. Подождите — программа сама всё установит (может понадобиться
   пару минут и интернет).
4. Откроется окно установщика — выберите папку (или оставьте
   как есть) и нажмите "Установить".
5. Готово. Дальше запускайте программу файлом "ЗАПУСК.bat" в
   папке, куда установили.

==================================================
КАК ПОЛУЧИТЬ COOKIES (нужно для входа в ваш аккаунт Яндекс)
==================================================
1. Откройте в браузере https://wordstat.yandex.ru и войдите в
   свой аккаунт Яндекс.
2. Нажмите клавишу F12 — откроется панель разработчика.
3. Перейдите на вкладку "Application" (или "Хранилище").
4. Слева откройте "Cookies" -> "https://wordstat.yandex.ru".
5. В таблице найдите строки Session_id и yandexuid, кликните
   по значению (колонка Value) дважды, чтобы выделить его
   целиком, и скопируйте (Ctrl+C).

Как ввести их в программу:
1. Запустите программу, наберите: /set и нажмите Enter.
2. Вставьте (Ctrl+V) значение Session_id, нажмите Enter.
3. Вставьте значение yandexuid, нажмите Enter.
4. Если написано "Авторизация успешна" — всё готово.

Cookies "протухают" через несколько часов — если программа
перестала находить данные, просто повторите /set заново.

==================================================
КАК ПРОВЕРИТЬ СЛОВА
==================================================
1. Наберите: /s и нажмите Enter.
2. Введите слова через запятую, например:
   пластиковые окна, входные двери, ремонт квартир
3. Укажите минимальный порог показов (или просто нажмите Enter
   для значения по умолчанию — 2500).
4. Дождитесь окончания проверки. Результаты появятся на экране
   и сохранятся в файл results.txt в папке программы.

==================================================
ВСЕ КОМАНДЫ ПРОГРАММЫ
==================================================
/set    — ввести или обновить cookies
/s      — проверить список слов (основная функция)
/t      — период проверки: месяц / неделя / год
/g      — регион: вся Россия / Москва / СПб и др.
/r      — очищать results.txt при каждом запуске, или
          сохранять историю всех проверок (не очищать).
          По умолчанию файл очищается при каждом запуске -
          командой /r можно один раз переключить на "сохранять",
          и настройка запомнится для следующих запусков.
/help   — список команд прямо в программе
/exit   — выход

Также можно просто напечатать одно слово без команды — программа
покажет его статистику, не сохраняя в файл.

==================================================
ЧАСТЫЕ ОШИБКИ
==================================================
"Доступ запрещен. Cookies устарели"
  -> Введите /set и получите cookies заново.

"No module named requests"
  -> Откройте командную строку и введите: pip install requests

Ошибка HTTP при проверке слова
  -> Программа теперь показывает точный текст ответа сервера
     под строкой ошибки — если проблема повторяется, пришлите
     этот текст разработчику.

==================================================
ВАЖНО
==================================================
Никому не передавайте файл yandex_cookies.txt — это временный
ключ доступа к вашему аккаунту Яндекс.
==================================================
"""

BG = "#12121c"
BG_PANEL = "#1b1b2c"
ACCENT = "#ffcc33"
ACCENT2 = "#7c5cff"
FG = "#f2f2f7"
FG_DIM = "#9a9ab0"
OK = "#4ade80"
ERR = "#ff6b6b"


class InstallerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Yandex Smart Checker \u2014 Установка")
        self.root.geometry("660x660")
        self.root.minsize(620, 560)
        self.root.configure(bg=BG)
        self.root.resizable(True, True)

        default_dir = os.path.join(os.path.expanduser("~"), "Desktop", APP_NAME)
        self.target_dir = tk.StringVar(value=default_dir)

        # Все обновления GUI из фонового потока идут ТОЛЬКО через эту очередь.
        # Сам фоновый поток никогда напрямую не вызывает методы Tkinter/Tcl -
        # это единственный по-настоящему надёжный способ, независимо от ОС,
        # диска установки и таймингов.
        self.gui_queue = queue.Queue()

        self.installed_folder = None
        self.installed_script = None

        self._build_header()
        self._build_body()
        self._build_footer()
        self._build_log()

        self.root.after(50, self._poll_queue)

    # ---------------- UI построение ----------------

    def _build_header(self):
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", pady=(28, 6), padx=30)

        title = tk.Label(
            header, text="YANDEX SMART CHECKER",
            font=("Segoe UI", 22, "bold"), fg=ACCENT, bg=BG
        )
        title.pack(anchor="w")

        subtitle = tk.Label(
            header, text="Установка программы для проверки частотности запросов",
            font=("Segoe UI", 11), fg=FG_DIM, bg=BG
        )
        subtitle.pack(anchor="w", pady=(2, 0))

        line = tk.Frame(self.root, bg=ACCENT2, height=2)
        line.pack(fill="x", padx=30, pady=(14, 0))

    def _build_body(self):
        panel = tk.Frame(self.root, bg=BG_PANEL, bd=0)
        panel.pack(fill="x", padx=30, pady=18)

        label = tk.Label(
            panel, text="Куда установить программу?",
            font=("Segoe UI", 12, "bold"), fg=FG, bg=BG_PANEL
        )
        label.pack(anchor="w", padx=18, pady=(16, 6))

        row = tk.Frame(panel, bg=BG_PANEL)
        row.pack(fill="x", padx=18, pady=(0, 16))

        entry = tk.Entry(
            row, textvariable=self.target_dir, font=("Segoe UI", 10),
            bg="#25253a", fg=FG, insertbackground=FG, relief="flat",
            highlightthickness=1, highlightbackground="#33334d",
            highlightcolor=ACCENT2
        )
        entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 10))

        browse_btn = self._make_button(row, "Обзор...", self.choose_folder, bg=ACCENT2)
        browse_btn.pack(side="right")

        hint = tk.Label(
            panel,
            text="Программа создаст подпапку " + APP_NAME + " в указанном месте (если её ещё нет). "
                 "Можно установить на любой диск (C:, D:, флешку и т.д.).",
            font=("Segoe UI", 9), fg=FG_DIM, bg=BG_PANEL, wraplength=540, justify="left"
        )
        hint.pack(anchor="w", padx=18, pady=(0, 16))

    def _build_log(self):
        log_frame = tk.Frame(self.root, bg=BG)
        log_frame.pack(side="top", fill="both", expand=True, padx=30, pady=(0, 6))

        self.log_text = tk.Text(
            log_frame, height=14, bg="#0c0c14", fg="#c9c9e0",
            font=("Consolas", 10), relief="flat", wrap="word",
            insertbackground=FG, state="disabled"
        )
        self.log_text.pack(fill="both", expand=True)
        self._append_log("Готов к установке. Выберите папку и нажмите \"Установить\".")

    def _build_footer(self):
        footer = tk.Frame(self.root, bg=BG)
        footer.pack(side="bottom", fill="x", padx=30, pady=18)

        self.install_btn = self._make_button(
            footer, "\U0001F680  Установить", self.start_install, bg=ACCENT, fg="#1b1b2c", bold=True
        )
        self.install_btn.pack(side="left", ipadx=10)

        self.open_btn = self._make_button(footer, "Открыть папку", self.open_folder, bg="#2a2a40")
        self.open_btn.pack(side="left", padx=(10, 0))
        self.open_btn.configure(state="disabled")

        self.run_btn = self._make_button(footer, "Запустить сейчас", self.run_now, bg="#2a2a40")
        self.run_btn.pack(side="left", padx=(10, 0))
        self.run_btn.configure(state="disabled")

    def _make_button(self, parent, text, command, bg, fg=None, bold=False):
        fg = fg or FG
        weight = "bold" if bold else "normal"
        btn = tk.Button(
            parent, text=text, command=command, bg=bg, fg=fg,
            activebackground=bg, activeforeground=fg,
            font=("Segoe UI", 10, weight), relief="flat",
            bd=0, padx=16, pady=8, cursor="hand2"
        )
        return btn

    # ---------------- Очередь GUI-обновлений (выполняется ТОЛЬКО в главном потоке) ----------------

    def _poll_queue(self):
        try:
            while True:
                action = self.gui_queue.get_nowait()
                action()
        except queue.Empty:
            pass
        self.root.after(50, self._poll_queue)

    def _append_log(self, message):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    # Эти три метода безопасно вызывать из ЛЮБОГО потока - они просто
    # кладут задачу в очередь, ничего не трогая в Tkinter напрямую.
    def log(self, message):
        self.gui_queue.put(lambda: self._append_log(message))

    def set_btn_state(self, btn, state):
        self.gui_queue.put(lambda: btn.configure(state=state))

    def show_error(self, title, message):
        self.gui_queue.put(lambda: messagebox.showerror(title, message))

    def set_installed_paths(self, folder, script):
        def _do():
            self.installed_folder = folder
            self.installed_script = script
        self.gui_queue.put(_do)

    # ---------------- Логика ----------------

    def choose_folder(self):
        chosen = filedialog.askdirectory(title="Выберите папку для установки")
        if chosen:
            self.target_dir.set(os.path.join(chosen, APP_NAME))

    def start_install(self):
        # StringVar читаем здесь, в главном потоке - это безопасно.
        # В фоновый поток передаём уже готовую обычную python-строку.
        folder = self.target_dir.get().strip()

        self.install_btn.configure(state="disabled")
        self.open_btn.configure(state="disabled")
        self.run_btn.configure(state="disabled")

        thread = threading.Thread(target=self._install_worker, args=(folder,), daemon=True)
        thread.start()

    def _install_worker(self, folder):
        # Эта функция выполняется в ФОНОВОМ потоке.
        # Внутри неё запрещено напрямую трогать любые объекты Tkinter/Tcl -
        # только через self.log / self.set_btn_state / self.show_error /
        # self.set_installed_paths, которые лишь кладут задачу в очередь.
        if not folder:
            self.show_error("Ошибка", "Укажите папку для установки.")
            self.set_btn_state(self.install_btn, "normal")
            return

        try:
            folder = os.path.abspath(folder)

            self.log("Создаю папку: " + folder)
            os.makedirs(folder, exist_ok=True)

            script_path = os.path.join(folder, "yandex_wordstat_checker.py")
            self.log("Записываю программу: yandex_wordstat_checker.py")
            with open(script_path, "w", encoding="utf-8") as f:
                f.write(CHECKER_SCRIPT)

            instr_path = os.path.join(folder, "instructions.txt")
            self.log("Записываю инструкцию: instructions.txt")
            with open(instr_path, "w", encoding="utf-8") as f:
                f.write(INSTRUCTIONS_TEXT)

            results_path = os.path.join(folder, "results.txt")
            self.log("Создаю пустой файл результатов: results.txt")
            with open(results_path, "w", encoding="utf-8") as f:
                f.write("Файл результатов. Заполнится после первой проверки слов.\n")

            bat_path = os.path.join(folder, "ЗАПУСК.bat")
            self.log("Создаю файл быстрого запуска: ЗАПУСК.bat")
            bat_content = (
                "@echo off\r\n"
                "chcp 65001 >nul\r\n"
                "cd /d \"%~dp0\"\r\n"
                "python yandex_wordstat_checker.py\r\n"
                "pause\r\n"
            )
            with open(bat_path, "w", encoding="utf-8") as f:
                f.write(bat_content)

            self.log("Проверяю наличие библиотеки requests...")
            self._ensure_requests()

            self.set_installed_paths(folder, script_path)

            self.log("")
            self.log("\u2705 Установка завершена успешно!")
            self.log("Папка программы: " + folder)
            self.log("Откройте instructions.txt, чтобы узнать, как получить cookies и запустить проверку.")

            self.set_btn_state(self.open_btn, "normal")
            self.set_btn_state(self.run_btn, "normal")

        except Exception as e:
            self.log("\u274C Ошибка установки: " + str(e))
            self.show_error("Ошибка установки", str(e))
        finally:
            self.set_btn_state(self.install_btn, "normal")

    def _ensure_requests(self):
        try:
            import requests  # noqa: F401
            self.log("Библиотека requests уже установлена.")
        except ImportError:
            self.log("Устанавливаю библиотеку requests, подождите...")
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", "requests", "-q"])
                self.log("Библиотека requests успешно установлена.")
            except Exception as e:
                self.log("\u26A0 Не удалось установить requests автоматически: " + str(e))
                self.log("Установите вручную командой: pip install requests")

    def open_folder(self):
        folder = self.installed_folder
        if not folder:
            return
        try:
            if sys.platform.startswith("win"):
                os.startfile(folder)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", folder])
            else:
                subprocess.Popen(["xdg-open", folder])
        except Exception as e:
            messagebox.showerror("Ошибка", "Не удалось открыть папку: " + str(e))

    def run_now(self):
        script = self.installed_script
        if not script:
            return
        try:
            if sys.platform.startswith("win"):
                subprocess.Popen(
                    ["cmd", "/k", sys.executable, script],
                    cwd=os.path.dirname(script)
                )
            else:
                subprocess.Popen(
                    [sys.executable, script],
                    cwd=os.path.dirname(script)
                )
        except Exception as e:
            messagebox.showerror("Ошибка", "Не удалось запустить программу: " + str(e))


def main():
    root = tk.Tk()
    app = InstallerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
