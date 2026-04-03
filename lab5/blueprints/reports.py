from flask import Blueprint, render_template, request, jsonify, Response, flash, redirect, url_for
from flask_login import login_required, current_user
from models import db, VisitLog, User, Role
from sqlalchemy import func, desc
import csv
import io
from decorators import check_rights

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')

@reports_bp.before_request
@login_required
def before_request():
    pass

@reports_bp.route('/visit-logs')
@check_rights()
def visit_logs():
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    query = VisitLog.query
    if current_user.role and current_user.role.name == 'Пользователь':
        query = query.filter(VisitLog.user_id == current_user.id)
    elif not current_user.role or current_user.role.name != 'Администратор':
        query = query.filter(VisitLog.user_id == current_user.id)
    
    pagination = query.order_by(desc(VisitLog.created_at)).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('reports/visit_logs.html', pagination=pagination)

@reports_bp.route('/page-stats')
@check_rights(required_role='Администратор')
def page_stats():
    stats = db.session.query(
        VisitLog.path,
        func.count(VisitLog.id).label('count')
    ).group_by(VisitLog.path).order_by(desc('count')).all()
    
    return render_template('reports/page_stats.html', stats=stats)

@reports_bp.route('/user-stats')
@check_rights(required_role='Администратор')
def user_stats():
    stats = db.session.query(
        VisitLog.user_id,
        func.count(VisitLog.id).label('count')
    ).group_by(VisitLog.user_id).order_by(desc('count')).all()
    
    user_stats = []
    for user_id, count in stats:
        if user_id:
            user = User.query.get(user_id)
            user_name = user.full_name if user else f'Пользователь {user_id}'
        else:
            user_name = 'Неаутентифицированный пользователь'
        user_stats.append({
            'user_name': user_name,
            'count': count,
            'user_id': user_id
        })
    
    return render_template('reports/user_stats.html', stats=user_stats)

@reports_bp.route('/export-csv/<report_type>')
@check_rights(required_role='Администратор')
def export_csv(report_type):
    if report_type == 'page_stats':
        stats = db.session.query(
            VisitLog.path,
            func.count(VisitLog.id).label('count')
        ).group_by(VisitLog.path).order_by(desc('count')).all()
        
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(['№', 'Страница', 'Количество посещений'])
        
        for idx, (path, count) in enumerate(stats, 1):
            writer.writerow([idx, path, count])
        
        output.seek(0)
        return Response(
            output.getvalue(),
            mimetype='text/csv',
            headers={'Content-Disposition': 'attachment; filename=page_stats.csv'}
        )
    
    elif report_type == 'user_stats':
        stats = db.session.query(
            VisitLog.user_id,
            func.count(VisitLog.id).label('count')
        ).group_by(VisitLog.user_id).order_by(desc('count')).all()
        
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(['№', 'Пользователь', 'Количество посещений'])
        
        for idx, (user_id, count) in enumerate(stats, 1):
            if user_id:
                user = User.query.get(user_id)
                user_name = user.full_name if user else f'Пользователь {user_id}'
            else:
                user_name = 'Неаутентифицированный пользователь'
            writer.writerow([idx, user_name, count])
        
        output.seek(0)
        return Response(
            output.getvalue(),
            mimetype='text/csv',
            headers={'Content-Disposition': 'attachment; filename=user_stats.csv'}
        )
    
    return jsonify({'error': 'Invalid report type'}), 400