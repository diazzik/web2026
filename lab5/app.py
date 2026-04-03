from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Role
from forms import LoginForm, UserCreateForm, UserEditForm, ChangePasswordForm
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from decorators import check_rights
from blueprints.reports import reports_bp
from models import VisitLog

app = Flask(__name__)
app.config['SECRET_KEY'] = 'very-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.register_blueprint(reports_bp)

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.context_processor
def utility_processor():
    return dict(enumerate=enumerate)

@app.route('/')
def index():
    users = User.query.all()
    return render_template('index.html', users=users)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(login=form.login.data).first()
        if user and user.verify_password(form.password.data):
            login_user(user)
            flash('Вы успешно вошли в систему', 'success')
            return redirect(url_for('index'))
        flash('Неверный логин или пароль', 'danger')
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('index'))

@app.route('/user/<int:user_id>')
@login_required
@check_rights(allow_self_edit=True)
def user_view(user_id):
    user = User.query.get_or_404(user_id)
    return render_template('user_view.html', user=user)

@app.route('/user/create', methods=['GET', 'POST'])
@login_required
@check_rights(required_role='Администратор')
def user_create():
    form = UserCreateForm()
    form.role_id.choices = [(0, 'Без роли')] + [(r.id, r.name) for r in Role.query.all()]
    
    if form.validate_on_submit():
        # Проверка на существующего пользователя
        existing_user = User.query.filter_by(login=form.login.data).first()
        if existing_user:
            flash('Пользователь с таким логином уже существует', 'danger')
            return render_template('user_form.html', form=form, title='Создание пользователя')
        
        # Создание нового пользователя
        user = User(
            login=form.login.data,
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            middle_name=form.middle_name.data,
            role_id=form.role_id.data if form.role_id.data != 0 else None
        )
        user.password = form.password.data
        
        try:
            db.session.add(user)
            db.session.commit()
            flash('Пользователь успешно создан', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка при создании пользователя: {str(e)}', 'danger')
    else:
        if form.errors:
            for field, errors in form.errors.items():
                for error in errors:
                    flash(f'Ошибка в поле {getattr(form, field).label.text}: {error}', 'danger')
    
    return render_template('user_form.html', form=form, title='Создание пользователя')

@app.route('/user/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
@check_rights(allow_self_edit=True)
def user_edit(user_id):
    user = User.query.get_or_404(user_id)
    form = UserEditForm(obj=user)
    form.role_id.choices = [(0, 'Без роли')] + [(r.id, r.name) for r in Role.query.all()]
    
    if form.validate_on_submit():
        user.first_name = form.first_name.data
        user.last_name = form.last_name.data
        user.middle_name = form.middle_name.data
        
        if current_user.role and current_user.role.name == 'Администратор':
            user.role_id = form.role_id.data if form.role_id.data != 0 else None
        
        try:
            db.session.commit()
            flash('Пользователь успешно обновлён', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка при обновлении пользователя: {str(e)}', 'danger')
    
    return render_template('user_form.html', form=form, user=user, title='Редактирование пользователя')

@app.route('/user/<int:user_id>/delete', methods=['POST'])
@login_required
@check_rights(required_role='Администратор')
def user_delete(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == 1:
        return jsonify({'success': False, 'error': 'Нельзя удалить главного администратора системы'}), 403
    if user.id == current_user.id:
        return jsonify({'success': False, 'error': 'Нельзя удалить самого себя'}), 403
    try:
        db.session.delete(user)
        db.session.commit()
        flash('Пользователь успешно удалён', 'success')
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    form = ChangePasswordForm()
    
    if form.validate_on_submit():
        if not current_user.verify_password(form.old_password.data):
            flash('Неверный текущий пароль', 'danger')
            return render_template('change_password.html', form=form)
        
        current_user.password = form.new_password.data
        try:
            db.session.commit()
            flash('Пароль успешно изменён', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка при смене пароля: {str(e)}', 'danger')
    
    return render_template('change_password.html', form=form)

@app.route('/visit-logs')
@login_required
@check_rights()
def visit_logs():
    return redirect(url_for('reports.visit_logs'))

@app.before_request
def log_visit():
    if request.endpoint and not request.endpoint.startswith('static'):
        visit_log = VisitLog(
            path=request.path,
            user_id=current_user.id if current_user.is_authenticated else None
        )
        db.session.add(visit_log)
        db.session.commit()

def init_db():
    with app.app_context():
        db.create_all()
        
        if Role.query.count() == 0:
            roles = [
                Role(name='Администратор', description='Полный доступ к системе'),
                Role(name='Пользователь', description='Обычный пользователь'),
                Role(name='Гость', description='Ограниченный доступ'),
                Role(name='Модератор', description='Модерация контента')
            ]
            db.session.add_all(roles)
            db.session.commit()
            print("Роли созданы")
        

if __name__ == '__main__':
    init_db()
    app.run(debug=True)