# create_users.py
from app import app
from models import db, User

def create_users():
    with app.app_context():
        # # Создаем администратора
        # admin = User(
        #     first_name='Админ',
        #     last_name='Системы',
        #     login='admin'
        # )
        # admin.set_password('admin123')
        
        # # Создаем обычного пользователя
        # user = User(
        #     first_name='Иван',
        #     last_name='Иванов',
        #     middle_name='Петрович',
        #     login='ivan'
        # )
        # user.set_password('qwerty')
        
        # # Создаем преподавателя
        # teacher = User(
        #     first_name='Мария',
        #     last_name='Сидорова',
        #     middle_name='Алексеевна',
        #     login='teacher'
        # )
        # teacher.set_password('teacher123')
        
        user1 = User(
            first_name='Антон',
            last_name='Антонов',
            middle_name='Антонович',
            login='anton'
        )
        user1.set_password('anton123')

        user2 = User(
            first_name='Петр',
            last_name='Петров',
            middle_name='Петрович',
            login='petr'
        )
        user2.set_password('petr123')

        user3 = User(
                    first_name='Александр',
                    last_name='Александров',
                    middle_name='Александрович',
                    login='alex'
                )
        user3.set_password('alex123')

        # Добавляем всех в БД
        db.session.add_all([ user1, user2, user3])
        db.session.commit()
        
        print("Пользователи успешно созданы:")
        print(f"  - admin (пароль: admin123)")
        print(f"  - ivan (пароль: qwerty)")
        print(f"  - teacher (пароль: teacher123)")

if __name__ == '__main__':
    create_users()