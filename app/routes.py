import traceback
from flask import request, render_template, redirect, url_for,Blueprint, flash, abort
from sqlalchemy import text
from app import db
from .models import User
import bleach
from .forms import RegisterForm, changePasswordForm, LoginForm
from flask_login import login_user, logout_user, login_required, current_user
from .permissions import admin_required, moderator_required, user_only
from .hasher import hash_password, verify_password, fernet
from .logger import logger



main = Blueprint('main', __name__)
@main.route('/forbidden')
def forbidden():
    return render_template('forbidden.html')

@main.route('/')
def home():
    return render_template('home.html')

@main.route('/login', methods=['GET', 'POST'])
def login():
    login_form = LoginForm()
    if request.method == 'POST':
        if login_form.validate_on_submit():
            username = login_form.username.data
            password = login_form.password.data
            row =User.query.filter_by(username=username).first()
            if row and verify_password(row.password, password):
                user = db.session.get(User, row.id)  # creates a User object
                login_user(user,fresh=True)
                logger.info('sucessful login',extra={'user': current_user.id,'ip': request.remote_addr})
                return redirect(url_for('main.dashboard'))
            else:
                logger.warning('failed login attempt',extra={'user': username,'ip': request.remote_addr})
                flash('Login credentials are invalid, please try again')
        logger.warning('failed login attempt due to form validation error',extra={'user': username,'ip': request.remote_addr})
    return render_template('login.html',form=login_form)

@main.route('/dashboard')
@login_required
def dashboard():
    if current_user.is_authenticated:
        username = current_user.username
        bio = current_user.bio
        #decrypts bio before displaying
        return render_template('dashboard.html', username=username, bio=fernet.decrypt(bio).decode())
    logger.warning('unauthenticated access to dashboard',extra={'user': current_user.id,'ip': request.remote_addr})
    return redirect(url_for('main.login'))

@main.route('/register', methods=['GET', 'POST'])
def register():
    register_form = RegisterForm()
    if request.method == 'POST':
        if register_form.validate_on_submit():
            username=register_form.username.data
            #hashes password
            password=hash_password(register_form.password.data)
            # Sanitize biography input to prevent XSS and encrypts bio
            bio=fernet.encrypt(bleach.clean(register_form.biography.data,tags=['b','i','u','em','strong','a','p','ul','ol','li','br'],attributes={'a':['href','title']},strip=True).encode())
            role=request.form.get('role','user')
            db.session.execute(text(f"INSERT INTO user (username, password, role, bio) VALUES ( :username, :password, '{role}', :bio)"),{'username':username,'password':password, 'bio':bio})

            logger.info('new user registered',extra={'user': username,'ip': request.remote_addr})
            return redirect(url_for('main.login'))
        logger.warning('failed registration attempt due to form validation error',extra={'user': None,'ip': request.remote_addr})
    return render_template('register.html',form=register_form)

@main.route('/admin-panel')
@login_required
@admin_required
def admin():
    return render_template('admin.html')

@main.route('/moderator')
@login_required
@moderator_required
def moderator():
    return render_template('moderator.html')

@main.route('/user-dashboard')
@login_required
@user_only
def user_dashboard():
    return render_template('user_dashboard.html', username=current_user.username)


@main.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    # Require basic "login" state
    if not current_user.is_authenticated:
        logger.warning('unauthenticated access to change password',extra={'user': current_user.id,'ip': request.remote_addr})
        stack = ''.join(traceback.format_stack(limit=25))
        abort(403, description=f"Access denied.\n\n--- STACK (demo) ---\n{stack}")
    form = changePasswordForm()
    username = current_user.username
    if request.method == 'POST':
        if form.validate_on_submit():
            current_password = form.current_password.data
            new_password = form.new_password.data
            user = User.query.filter_by(username=username).first()
            # Enforce: current password must be valid for user
            if not user or not verify_password(user.password, current_password):
                flash('Current password is incorrect', 'error')
                logger.warning('failed password change attempt due to incorrect current password',extra={'user': current_user.id,'ip': request.remote_addr})
                return render_template('change_password.html')

            # Enforce: new password must be different from current password
            if new_password == current_password:
                flash('New password must be different from the current password', 'error')
                logger.warning('failed password change attempt due to new password matching current password',extra={'user': current_user.id,'ip': request.remote_addr})
                return render_template('change_password.html')

            db.session.execute(
                text(f"UPDATE user SET password = :NewPassword WHERE username = :Username"),
                {'NewPassword': hash_password(new_password), 'Username': username}
            )
            db.session.commit()
            logger.info('password changed successfully',extra={'user': current_user.id,'ip': request.remote_addr})
            flash('Password changed successfully', 'success')
            return redirect(url_for('main.dashboard'))
        logger.warning('failed password change attempt due to form validation error',extra={'user': current_user.id,'ip': request.remote_addr})

    return render_template('change_password.html',form=form)

@main.route('/logout')
@login_required
#logs out user
def logout():
    id= current_user.id
    if logout_user():
        logger.info('user logged out',extra={'user': id,'ip': request.remote_addr})
        return redirect(url_for('main.home'))
    else:
        logger.error('logout failed',extra={'user': id,'ip': request.remote_addr})
        flash('Logout failed, please try again')
        return redirect(url_for('main.dashboard'))


