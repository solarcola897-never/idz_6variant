import unittest
import json
import os
from control import UserControl


class TestUserControl(unittest.TestCase):

    def setUp(self):
        """Подготовка перед тестом"""
        self.test_users = {
            "alice": {"role": "admin", "resources": ["server1", "db1"]},
            "bob": {"role": "user", "resources": ["server1"]}
        }
        with open("test_users.json", "w", encoding='utf-8') as f:
            json.dump(self.test_users, f)
        self.manager = UserControl("test_users.json")

    def tearDown(self):
        """Очистка после теста"""
        for f in ["test_users.json", "report.json", "state.json", "empty.json", "corrupted.json"]:
            if os.path.exists(f):
                os.remove(f)

    # Добавление пользователя

    def test_add_user_success(self):
        """Позитивный тест: добавление пользователя"""
        result = self.manager.add_user("diana", "guest", ["server3"])
        self.assertTrue(result)
        self.assertIn("diana", self.manager._users)

    def test_add_user_duplicate(self):
        """Негативный тест: добавление существующего пользователя"""
        result = self.manager.add_user("alice", "user", [])
        self.assertFalse(result)

    # Удаление пользователя

    def test_delete_user_success(self):
        """Позитивный тест: удаление пользователя"""
        result = self.manager.delete_user("alice")
        self.assertTrue(result)
        self.assertNotIn("alice", self.manager._users)

    def test_delete_user_not_found(self):
        """Негативный тест: удаление несуществующего пользователя"""
        result = self.manager.delete_user("nonexistent")
        self.assertFalse(result)

    # Добавление ресурсов

    def test_add_resources_success(self):
        """Позитивный тест: добавление ресурсов пользователю"""
        result = self.manager.add_resources("alice", ["new_server"])
        self.assertTrue(result)
        self.assertIn("new_server", self.manager._users["alice"]["resources"])

    def test_add_resources_user_not_found(self):
        """Негативный тест: добавление ресурсов несуществующему пользователю"""
        result = self.manager.add_resources("nonexistent", ["server1"])
        self.assertFalse(result)

    # Удаление ресурсов

    def test_remove_resources_success(self):
        """Позитивный тест: удаление ресурсов у пользователя"""
        result = self.manager.remove_resources("alice", ["server1"])
        self.assertTrue(result)
        self.assertNotIn("server1", self.manager._users["alice"]["resources"])

    def test_remove_resources_user_not_found(self):
        """Негативный тест: удаление ресурсов у несуществующего пользователя"""
        result = self.manager.remove_resources("nonexistent", ["server1"])
        self.assertFalse(result)

    # Поиск пользователей по ресурсу

    def test_get_users_by_resource_success(self):
        """Позитивный тест: поиск пользователей по существующему ресурсу"""
        result = self.manager.get_users_by_resource("server1")
        self.assertEqual(len(result), 2)
        self.assertIn("alice", result)

    def test_get_users_by_resource_not_found(self):
        """Негативный тест: поиск по несуществующему ресурсу"""
        result = self.manager.get_users_by_resource("nonexistent")
        self.assertEqual(result, [])

    # Распределение ролей

    def test_get_role_distribution_success(self):
        """Позитивный тест: подсчет распределения ролей в процентах"""
        result = self.manager.get_role_distribution()
        self.assertEqual(result["admin"], 50.0)
        self.assertEqual(result["user"], 50.0)

    def test_get_role_distribution_empty(self):
        """Граничный тест: пустая база пользователей"""
        with open("empty.json", "w") as f:
            json.dump({}, f)
        empty_manager = UserControl("empty.json")
        self.assertEqual(empty_manager.get_role_distribution(), {})
        os.remove("empty.json")

    # Пользователь с максимальным количеством ресурсов

    def test_find_user_with_max_resources_success(self):
        """Позитивный тест: поиск пользователя с максимальным количеством ресурсов"""
        name, count = self.manager.find_user_with_max_resources()
        self.assertEqual(name, "alice")
        self.assertEqual(count, 2)

    def test_find_user_with_max_resources_empty(self):
        """Граничный тест: пустая база пользователей"""
        with open("empty.json", "w") as f:
            json.dump({}, f)
        empty_manager = UserControl("empty.json")
        name, count = empty_manager.find_user_with_max_resources()
        self.assertIsNone(name)
        self.assertEqual(count, 0)
        os.remove("empty.json")

    # Генерация отчета

    def test_generate_report_success(self):
        """Позитивный тест: генерация аналитического отчета"""
        self.manager.generate_report("report.json")
        self.assertTrue(os.path.exists("report.json"))
        with open("report.json", "r") as f:
            report = json.load(f)
        self.assertEqual(report["total_users"], 2)

    # Сериализация и десериализация

    def test_to_dict_success(self):
        """Позитивный тест: сериализация объекта в словарь"""
        data = self.manager.to_dict()
        self.assertIn("users", data)
        self.assertEqual(len(data["users"]), 2)

    def test_from_dict_success(self):
        """Позитивный тест: восстановление объекта из словаря"""
        data = {"users": {"test": {"role": "admin", "resources": []}}}
        self.manager.from_dict(data)
        self.assertIn("test", self.manager._users)

    # Сохранение и загрузка состояния

    def test_save_state_success(self):
        """Позитивный тест: сохранение состояния в файл"""
        self.manager.save_state("state.json")
        self.assertTrue(os.path.exists("state.json"))

    def test_load_state_success(self):
        """Позитивный тест: загрузка состояния из файла"""
        self.manager.save_state("state.json")
        new_manager = UserControl("test_users.json")
        result = new_manager.load_state("state.json")
        self.assertTrue(result)
        self.assertEqual(len(new_manager._users), 2)

    def test_load_state_not_found(self):
        """Негативный тест: загрузка из несуществующего файла"""
        result = self.manager.load_state("nonexistent.json")
        self.assertFalse(result)

    def test_load_state_corrupted(self):
        """Негативный тест: загрузка из поврежденного JSON файла"""
        with open("corrupted.json", "w") as f:
            f.write("{invalid json}")
        result = self.manager.load_state("corrupted.json")
        self.assertFalse(result)

    # Загрузка данных

    def test_load_data_file_not_found(self):
        """Негативный тест: файл с данными не найден"""
        manager = UserControl("nonexistent.json")
        self.assertEqual(len(manager._users), 0)

    def test_load_data_corrupted(self):
        """Негативный тест: поврежденный JSON файл с данными"""
        with open("corrupted.json", "w") as f:
            f.write("{invalid json}")
        manager = UserControl("corrupted.json")
        self.assertEqual(len(manager._users), 0)

    def test_load_data_empty(self):
        """Граничный тест: пустой JSON файл"""
        with open("empty.json", "w") as f:
            json.dump({}, f)
        manager = UserControl("empty.json")
        self.assertEqual(len(manager._users), 0)

    # Свойства класса

    def test_user_count_property(self):
        """Позитивный тест: свойство user_count возвращает количество пользователей"""
        self.assertEqual(self.manager.user_count, 2)

    def test_roles_stats_property(self):
        """Позитивный тест: свойство roles_stats возвращает статистику по ролям"""
        stats = self.manager.roles_stats
        self.assertEqual(stats["admin"], 1)
        self.assertEqual(stats["user"], 1)

    # Генератор

    def test_read_users_generator(self):
        """Позитивный тест: генератор для чтения пользователей"""
        users = list(self.manager.read_users_generator())
        self.assertEqual(len(users), 2)


if __name__ == "__main__":
    unittest.main()