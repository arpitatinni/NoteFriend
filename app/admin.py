from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import Paper, User
from functools import wraps

admin = Blueprint('admin', __name__, url_prefix='/admin')


# ── Admin-only decorator ───────────────────────────────────────────────────
# This works like @login_required but also checks if the user is an admin
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in first.', 'danger')
            return redirect(url_for('auth.login'))
        if not current_user.is_admin:
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('main.home'))
        return f(*args, **kwargs)
    return decorated_function


# ── Admin dashboard ────────────────────────────────────────────────────────
@admin.route('/')
@admin_required
def dashboard():
    pending  = Paper.query.filter_by(is_approved=False)\
                          .order_by(Paper.uploaded_at.desc()).all()
    approved = Paper.query.filter_by(is_approved=True)\
                          .order_by(Paper.uploaded_at.desc()).all()
    users    = User.query.order_by(User.created_at.desc()).all()

    return render_template('admin/dashboard.html',
        pending  = pending,
        approved = approved,
        users    = users
    )


# ── Approve a paper ────────────────────────────────────────────────────────
@admin.route('/approve/<int:paper_id>')
@admin_required
def approve(paper_id):
    paper = Paper.query.get_or_404(paper_id)
    paper.is_approved = True
    db.session.commit()
    flash(f'"{paper.title}" has been approved and is now public.', 'success')
    return redirect(url_for('admin.dashboard'))


# ── Reject a paper ─────────────────────────────────────────────────────────
@admin.route('/reject/<int:paper_id>')
@admin_required
def reject(paper_id):
    paper = Paper.query.get_or_404(paper_id)
    # Remove from database entirely
    db.session.delete(paper)
    db.session.commit()
    flash(f'"{paper.title}" has been rejected and deleted.', 'danger')
    return redirect(url_for('admin.dashboard'))


# ── Unapprove a paper (pull it back from public) ───────────────────────────
@admin.route('/unapprove/<int:paper_id>')
@admin_required
def unapprove(paper_id):
    paper = Paper.query.get_or_404(paper_id)
    paper.is_approved = False
    db.session.commit()
    flash(f'"{paper.title}" has been unpublished.', 'warning')
    return redirect(url_for('admin.dashboard'))