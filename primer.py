from control import UserControl

def main():
    manager = UserControl('users.json')

    print("\n1. Добавление пользователя:")
    result = manager.add_user("vasya", "admin", ["server1", "db1"])
    print(f"   Добавлен vasya: {result}")

    result = manager.add_user("vasya", "user", ["server2"])
    print(f"   Попытка добавить vasya еще раз: {result}")

    print("\n2. Удаление пользователя:")
    result = manager.delete_user("vasya")
    print(f"   Удален vasya: {result}")

    print("\n3. Изменение прав:")
    first_user = list(manager._users.keys())[0]
    print(f"   Пользователь: {first_user}")
    print(f"   Ресурсы до: {manager._users[first_user]['resources']}")

    manager.add_resources(first_user, ["new_server", "new_db"])
    print(f"   После добавления: {manager._users[first_user]['resources']}")

    manager.remove_resources(first_user, ["new_server"])
    print(f"   После удаления: {manager._users[first_user]['resources']}")

    print("\n4. Поиск по ресурсу 'server1':")
    users = manager.get_users_by_resource("server1")
    print(f"   Найдено: {len(users)}")
    print(f"   {users[:5]}..." if len(users) > 5 else f"   {users}")

    print("\n5. Распределение ролей:")
    distribution = manager.get_role_distribution()
    for role, percent in distribution.items():
        print(f"   {role}: {percent}%")

    print("\n6. Пользователь с макс. ресурсами:")
    name, count = manager.find_user_with_max_resources()
    print(f"   {name}: {count} ресурсов")

    print("\n7. Генерация отчета:")
    manager.generate_report('report.json')

    print("\n8. Сохранение и загрузка состояния:")
    manager.save_state('state.json')
    manager.load_state('state.json')

if __name__ == "__main__":
    main()