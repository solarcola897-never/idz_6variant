import json
import datetime
import logging

# логирование
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    filename='app.log',
    encoding='utf-8'
)
logger = logging.getLogger(__name__)


class UserControl:

    def __init__(self, filename='users.json'):
        self._filename = filename
        self._users = {}
        self._load_data()
        logger.info(f"Загружено {len(self._users)} пользователей")

    def _load_data(self):
        try:
            with open(self._filename, 'r', encoding='utf-8') as f:
                self._users = json.load(f)
        except FileNotFoundError:
            logger.warning(f"Файл {self._filename} не найден")
            self._users = {}
        except json.JSONDecodeError as e:
            logger.error(f"Ошибка JSON: {e}")
            self._users = {}

    @property
    def user_count(self):
        return len(self._users)

    @property
    def roles_stats(self):
        role_counts = {}
        for data in self._users.values():
            role = data['role']
            role_counts[role] = role_counts.get(role, 0) + 1
        return role_counts

    def read_users_generator(self):
        for name, data in self._users.items():
            yield name, data

    def add_user(self, name, role, resources):
        if name in self._users:
            logger.warning(f"Попытка добавить существующего: {name}")
            return False

        self._users[name] = {"role": role, "resources": resources.copy()}
        logger.info(f"Добавлен пользователь: {name}")
        return True

    def delete_user(self, name):
        if name not in self._users:
            logger.warning(f"Попытка удалить несуществующего: {name}")
            return False

        del self._users[name]
        logger.info(f"Удален пользователь: {name}")
        return True

    def add_resources(self, name, resources):
        if name not in self._users:
            logger.warning(f"Пользователь не найден: {name}")
            return False

        for res in resources:
            if res not in self._users[name]["resources"]:
                self._users[name]["resources"].append(res)

        logger.info(f"Добавлены ресурсы {resources} для {name}")
        return True

    def remove_resources(self, name, resources):
        if name not in self._users:
            logger.warning(f"Пользователь не найден: {name}")
            return False

        for res in resources:
            if res in self._users[name]["resources"]:
                self._users[name]["resources"].remove(res)

        logger.info(f"Удалены ресурсы {resources} у {name}")
        return True

    def get_users_by_resource(self, resource):
        result = [
            name for name, data in self._users.items()
            if resource in data["resources"]
        ]
        logger.info(f"По ресурсу '{resource}' найдено {len(result)} пользователей")
        return result

    def get_role_distribution(self):
        if not self._users:
            return {}

        role_counts = {}
        for data in self._users.values():
            role = data['role']
            role_counts[role] = role_counts.get(role, 0) + 1

        total = len(self._users)
        distribution = {
            role: round((count / total) * 100, 2)
            for role, count in role_counts.items()
        }

        logger.info(f"Распределение ролей: {distribution}")
        return distribution

    def find_user_with_max_resources(self):
        if not self._users:
            return None, 0

        max_name = None
        max_count = -1

        for name, data in self._users.items():
            count = len(data["resources"])
            if count > max_count:
                max_count = count
                max_name = name

        logger.info(f"Максимум ресурсов у {max_name}: {max_count}")
        return max_name, max_count

    def generate_report(self, filename='report.json'):
        users_by_resource = {}
        for name, data in self._users.items():
            for res in data["resources"]:
                if res not in users_by_resource:
                    users_by_resource[res] = []
                users_by_resource[res].append(name)

        max_name, max_count = self.find_user_with_max_resources()
        max_user_info = None
        if max_name:
            max_user_info = {
                "name": max_name,
                "resource_count": max_count,
                "resources": self._users[max_name]["resources"]
            }

        all_resources = set()
        for data in self._users.values():
            for res in data["resources"]:
                all_resources.add(res)

        report = {
            "total_users": len(self._users),
            "roles_distribution": self.get_role_distribution(),
            "users_by_resource": users_by_resource,
            "max_resources_user": max_user_info,
            "total_resources": len(all_resources),
            "timestamp": datetime.datetime.now().isoformat()
        }

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        logger.info(f"Отчет сохранен в {filename}")
        print(f"Отчет сохранен в {filename}")

    def to_dict(self):
        return {
            "users": self._users,
            "filename": self._filename,
            "timestamp": datetime.datetime.now().isoformat()
        }

    def from_dict(self, data):
        self._users = data.get("users", {})
        self._filename = data.get("filename", "users.json")
        logger.info(f"Восстановлено {len(self._users)} пользователей")

    def save_state(self, filename='state.json'):
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)
        logger.info(f"Состояние сохранено в {filename}")
        print(f"Состояние сохранено в {filename}")

    def load_state(self, filename='state.json'):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.from_dict(data)
            logger.info(f"Состояние загружено из {filename}")
            print(f"Состояние загружено из {filename}")
            return True
        except FileNotFoundError:
            logger.error(f"Файл {filename} не найден")
            print(f"Файл {filename} не найден")
            return False
        except json.JSONDecodeError as e:
            logger.error(f"Ошибка JSON: {e}")
            print(f"Ошибка в файле {filename}")
            return False