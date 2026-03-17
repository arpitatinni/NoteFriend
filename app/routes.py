import os
import uuid
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app import db, allowed_file
from app.models import Paper, Course, Department, Tag

main = Blueprint('main', __name__)


# ── Homepage ───────────────────────────────────────────────────────────────
@main.route('/')
def home():
    return render_template('main/home.html')


# ── Upload paper ───────────────────────────────────────────────────────────
@main.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    departments = Department.query.order_by(Department.name).all()
    courses     = Course.query.order_by(Course.name).all()

    if request.method == 'POST':
        title       = request.form.get('title', '').strip()
        year        = request.form.get('year', '').strip()
        course_id   = request.form.get('course_id')
        tags_input  = request.form.get('tags', '').strip()
        file        = request.files.get('file')

        # ── Validation ─────────────────────────────────────────────────────
        if not title:
            flash('Please enter a title.', 'danger')
            return redirect(url_for('main.upload'))

        if not year.isdigit() or not (2000 <= int(year) <= 2100):
            flash('Please enter a valid year (e.g. 2023).', 'danger')
            return redirect(url_for('main.upload'))

        if not course_id:
            flash('Please select a course.', 'danger')
            return redirect(url_for('main.upload'))

        if not file or file.filename == '':
            flash('Please select a PDF file to upload.', 'danger')
            return redirect(url_for('main.upload'))

        if not allowed_file(file.filename):
            flash('Only PDF files are allowed.', 'danger')
            return redirect(url_for('main.upload'))

        # ── Save the file ──────────────────────────────────────────────────
        # secure_filename removes dangerous characters from the filename
        # uuid makes every filename unique so files never overwrite each other
        original_name = secure_filename(file.filename)
        unique_name   = f"{uuid.uuid4().hex}_{original_name}"
        save_path     = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_name)
        file.save(save_path)

        # ── Handle tags ────────────────────────────────────────────────────
        # Tags are comma separated: "midterm, 2023, CSE"
        tag_objects = []
        if tags_input:
            tag_names = [t.strip().lower() for t in tags_input.split(',') if t.strip()]
            for tag_name in tag_names:
                # If the tag already exists reuse it, otherwise create it
                tag = Tag.query.filter_by(name=tag_name).first()
                if not tag:
                    tag = Tag(name=tag_name)
                    db.session.add(tag)
                tag_objects.append(tag)

        # ── Save to database ───────────────────────────────────────────────
        paper = Paper(
            title       = title,
            filename    = unique_name,
            year        = int(year),
            course_id   = int(course_id),
            uploader_id = current_user.id,
            is_approved = False   # goes to mod queue first
        )
        paper.tags = tag_objects
        db.session.add(paper)
        db.session.commit()

        flash('Paper uploaded! It will appear publicly once an admin approves it.', 'success')
        return redirect(url_for('main.home'))

    return render_template('main/upload.html', departments=departments, courses=courses)


# ── Get courses by department (for the dynamic dropdown) ──────────────────
@main.route('/courses/<int:department_id>')
def get_courses(department_id):
    from flask import jsonify
    courses = Course.query.filter_by(department_id=department_id).all()
    return jsonify([{'id': c.id, 'name': c.name, 'code': c.code} for c in courses])