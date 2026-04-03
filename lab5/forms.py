from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length, ValidationError, EqualTo
import re

class PasswordValidator:
    def __init__(self, message=None):
        self.message = message

    def __call__(self, form, field):
        password = field.data
        if not password:
            raise ValidationError('Пароль не может быть пустым')
        
        errors = []
        
        if len(password) < 8:
            errors.append('не менее 8 символов')
        if len(password) > 128:
            errors.append('не более 128 символов')
        if not re.search(r'[A-Z]', password):
            errors.append('как минимум одна заглавная буква')
        if not re.search(r'[a-z]', password):
            errors.append('как минимум одна строчная буква')
        if not re.search(r'[0-9]', password):
            errors.append('как минимум одна цифра')
        if re.search(r'\s', password):
            errors.append('без пробелов')
        if not re.match(r'^[A-Za-zА-Яа-яёЁ0-9~!?@#$%^&*_\-+()\[\]{}></\\|"\'.,:;]+$', password):
            errors.append('только латиница, кириллица, цифры и спецсимволы')
        
        if errors:
            raise ValidationError('; '.join(errors))

class LoginValidator:
    def __init__(self, message=None):
        self.message = message

    def __call__(self, form, field):
        login = field.data
        if not login:
            raise ValidationError('Логин не может быть пустым')
        
        if len(login) < 5:
            raise ValidationError('Логин должен содержать не менее 5 символов')
        
        if not re.match(r'^[A-Za-z0-9]+$', login):
            raise ValidationError('Логин может содержать только латинские буквы и цифры')

class LoginForm(FlaskForm):
    login = StringField('Логин', validators=[DataRequired()])
    password = PasswordField('Пароль', validators=[DataRequired()])
    submit = SubmitField('Войти')

class UserCreateForm(FlaskForm):
    login = StringField('Логин', validators=[
        DataRequired(message='Логин обязателен для заполнения'),
        LoginValidator()
    ])
    password = PasswordField('Пароль', validators=[
        DataRequired(message='Пароль обязателен для заполнения'),
        PasswordValidator()
    ])
    last_name = StringField('Фамилия')
    first_name = StringField('Имя', validators=[
        DataRequired(message='Имя обязательно для заполнения')
    ])
    middle_name = StringField('Отчество')
    role_id = SelectField('Роль', coerce=int, default=0)
    submit = SubmitField('Создать')
    
    def __init__(self, *args, **kwargs):
        super(UserCreateForm, self).__init__(*args, **kwargs)
        self.role_id.choices = [(0, 'Без роли')]

class UserEditForm(FlaskForm):
    last_name = StringField('Фамилия')
    first_name = StringField('Имя', validators=[DataRequired(message='Имя не может быть пустым')])
    middle_name = StringField('Отчество')
    role_id = SelectField('Роль', coerce=int)
    submit = SubmitField('Сохранить')

class ChangePasswordForm(FlaskForm):
    old_password = PasswordField('Старый пароль', validators=[DataRequired()])
    new_password = PasswordField('Новый пароль', validators=[DataRequired(), PasswordValidator()])
    confirm_password = PasswordField('Повторите новый пароль', validators=[DataRequired(), EqualTo('new_password', message='Пароли не совпадают')])
    submit = SubmitField('Изменить пароль')

class UserProfileEditForm(UserEditForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if hasattr(self, 'role_id'):
            self.role_id.validators = []