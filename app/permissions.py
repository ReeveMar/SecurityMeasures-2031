from functools import wraps
from flask import request, redirect, url_for,abort
import traceback
from flask_login import current_user
from .logger import logger
# Decorator to restrict access to admin users only
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.role != 'admin':
            logger.warning('unauthorized access attempt to admin-only route',extra={'user': current_user.id,'ip': request.remote_addr})
            stack = ''.join(traceback.format_stack(limit=25))
            abort(403, description=f"Access denied.\n\n--- STACK (demo) ---\n{stack}")
        return f(*args, **kwargs)
    return decorated_function
# Decorator to restrict access to moderator users only
def moderator_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.role != 'moderator':
            logger.warning('unauthorized access attempt to moderator-only route',extra={'user': current_user.id,'ip': request.remote_addr})
            stack = ''.join(traceback.format_stack(limit=25))
            abort(403, description=f"Access denied.\n\n--- STACK (demo) ---\n{stack}")
        return f(*args, **kwargs)
    return decorated_function
#Decorator to restrict access to regular users only
def user_only(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.role != 'user':
            logger.warning('unauthorized access attempt to user-only route',extra={'user': current_user.id,'ip': request.remote_addr})
            stack = ''.join(traceback.format_stack(limit=25))
            abort(403, description=f"Access denied.\n\n--- STACK (demo) ---\n{stack}")
        return f(*args, **kwargs)
    return decorated_function