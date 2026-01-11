from flask import render_template
from .logger import logger
def init_app(app):
    @app.errorhandler(403)
    def forbidden_error(error):
        logger.error('403 Forbidden error encountered',extra={'unhandled error': str(error)})
        return render_template('forbidden.html'), 403
    @app.errorhandler(404)
    def not_found_error(error):
        logger.error('404 Not Found error encountered',extra={'unhandled error': str(error)})
        return render_template('not_found.html'), 404
    @app.errorhandler(500)
    def internal_error(error):
        logger.error('500 Internal Server Error encountered',extra={'unhandled error': str(error)})
        return render_template('internal_error.html'), 500
    @app.errorhandler(400)
    def bad_request_error(error):
        logger.error('400 Bad Request error encountered',extra={'unhandled error': str(error)})
        return render_template('bad_request.html'), 400