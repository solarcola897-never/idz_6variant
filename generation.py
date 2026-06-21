"""
Модуль генерации тестовых данных с использованием Faker
Генерирует 1000+ пользователей для системы авторизации
"""
import json
import random
from faker import Faker

# Инициализация Faker
fake = Faker('en_US')  # Английские имена

# Доступные роли
roles = ['admin', 'user', 'moderator', 'guest']

# Доступные ресурсы
resources = [
    'server1', 'server2', 'server3', 'server4', 'server5',
    'db1', 'db2', 'db3', 'db4', 'db5',
    'storage1', 'storage2', 'storage3',
    'api1', 'api2', 'api3', 'api4'
]

def generate_users(count=1000):
    users = {}
    used_names = set()

    for _ in range(count):
        # Генерируем простое английское имя
        while True:
            name = fake.first_name().lower()

            # Если имя уже есть, добавляем цифру
            if name in used_names:
                name = f"{name}{random.randint(1, 999)}"

            if name not in used_names:
                used_names.add(name)
                break

        # Случайная роль
        role = random.choice(roles)

        # Случайное количество ресурсов (1-5)
        num_resources = random.randint(1, 5)
        user_resources = random.sample(resources, num_resources)

        users[name] = {
            "role": role,
            "resources": user_resources
        }

    return users

def save_users(users, filename='users.json'):
    """Сохраняет пользователей в JSON файл"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(users, f, ensure_ascii=False, indent=2)
    print(f"Сохранено {len(users)} пользователей в {filename}")

def show_stats(users):
    """Показывает статистику по ролям"""
    roles_count = {}
    for data in users.values():
        role = data['role']
        roles_count[role] = roles_count.get(role, 0) + 1

    print("\nРаспределение ролей:")
    for role, count in sorted(roles_count.items()):
        percent = (count / len(users)) * 100
        print(f"  {role}: {count} ({percent:.1f}%)")

def show_sample(users, n=5):
    """Показывает пример первых n пользователей"""
    print(f"\nПример первых {n} пользователей:")
    for i, (name, data) in enumerate(list(users.items())[:n], 1):
        print(f"{i}. {name}: {data}")

if __name__ == "__main__":
    print("Генерация 1000 пользователей...")

    users = generate_users(1000)

    # Показываем пример
    show_sample(users)

    # Показываем статистику
    show_stats(users)

    # Сохраняем в JSON
    save_users(users)

    print("\nГотово!")