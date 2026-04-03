from functools import wraps
from flask import flash, redirect, url_for, request
from flask_login import current_user

def check_rights(required_role=None, allow_self_edit=False):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Необходимо авторизоваться для доступа к этой странице', 'danger')
                return redirect(url_for('login'))
            
            if required_role == 'Администратор':
                if not current_user.role or current_user.role.name != 'Администратор':
                    flash('У вас недостаточно прав для доступа к данной странице.', 'danger')
                    return redirect(url_for('index'))
                return f(*args, **kwargs)
            
            if allow_self_edit and 'user_id' in kwargs:
                user_id = kwargs['user_id']
                if current_user.id == user_id:
                    return f(*args, **kwargs)
                elif current_user.role and current_user.role.name == 'Администратор':
                    return f(*args, **kwargs)
                else:
                    flash('У вас недостаточно прав для доступа к данной странице.', 'danger')
                    return redirect(url_for('index'))
            
            if 'reports' in request.endpoint and current_user.role and current_user.role.name == 'Пользователь':
                if request.endpoint == 'reports.visit_logs':
                    return f(*args, **kwargs)
                else:
                    flash('У вас недостаточно прав для доступа к данной странице.', 'danger')
                    return redirect(url_for('index'))
            
            if current_user.role and current_user.role.name == 'Администратор':
                return f(*args, **kwargs)
            
            flash('У вас недостаточно прав для доступа к данной странице.', 'danger')
            return redirect(url_for('index'))
        return decorated_function
    return decorator