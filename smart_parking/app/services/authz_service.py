from functools import wraps

from flask import current_app, flash, redirect, session, url_for


def is_admin_user(user) -> bool:
    if session.get("is_admin_logged_in"):
        return True
    if not user or not getattr(user, "is_authenticated", False):
        return False
    admin_emails = current_app.config.get("ADMIN_EMAILS", [])
    return user.email.lower() in admin_emails


def admin_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        from flask_login import current_user

        if not is_admin_user(current_user):
            flash("Please login as admin.", "error")
            return redirect(url_for("admin.admin_login"))
        return view_func(*args, **kwargs)

    return wrapped

