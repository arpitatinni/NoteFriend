import os
import uuid
from flask import (Blueprint, render_template, redirect, url_for,
                   flash, request, current_app, jsonify, send_from_directory)
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app import db, allowed_file
from app.models import Paper, Tag

main = Blueprint('main', __name__)


# ── Homepage ───────────────────────────────────────────────────────────────
@main.route('/')
def home():
    from app.models import User
    recent_papers = Paper.query.filter_by(is_approved=True)\
                               .order_by(Paper.uploaded_at.desc())\
                               .limit(6).all()
    total_papers  = Paper.query.filter_by(
                        is_approved=True, file_type='Past Paper').count()
    total_notes   = Paper.query.filter_by(
                        is_approved=True, file_type='Note').count()
    total_courses = db.session.query(Paper.course_code)\
                              .filter_by(is_approved=True)\
                              .distinct().count()
    total_users   = User.query.count()

    return render_template('main/home.html',
        recent_papers = recent_papers,
        total_papers  = total_papers,
        total_notes   = total_notes,
        total_courses = total_courses,
        total_users   = total_users
    )


# ── Search & filter ────────────────────────────────────────────────────────
@main.route('/search')
def search():
    query      = request.args.get('q', '').strip()
    department = request.args.get('department', '').strip()
    year       = request.args.get('year', '').strip()
    tag_name   = request.args.get('tag', '').strip()
    file_type  = request.args.get('file_type', '').strip()

    # Distinct values for filter dropdowns
    all_tags = Tag.query.order_by(Tag.name).all()
    years = [y[0] for y in
             db.session.query(Paper.year)
                       .filter_by(is_approved=True)
                       .distinct()
                       .order_by(Paper.year.desc()).all()]
    departments = [d[0] for d in
                   db.session.query(Paper.department)
                             .filter_by(is_approved=True)
                             .distinct()
                             .order_by(Paper.department).all()]

    # Start with all approved papers
    papers = Paper.query.filter_by(is_approved=True)

    # Search across title, course code, course name
    if query:
        papers = papers.filter(
            db.or_(
                Paper.title.ilike(f'%{query}%'),
                Paper.course_code.ilike(f'%{query}%'),
                Paper.course_name.ilike(f'%{query}%'),
            )
        )

    # Filter by department
    if department:
        papers = papers.filter(
            Paper.department.ilike(f'%{department}%')
        )

    # Filter by year
    if year and year.isdigit():
        papers = papers.filter(Paper.year == int(year))

    # Filter by tag
    if tag_name:
        papers = papers.filter(
            Paper.tags.any(Tag.name == tag_name.lower())
        )

    # Filter by type (Note or Past Paper)
    if file_type:
        papers = papers.filter(Paper.file_type == file_type)

    papers = papers.order_by(Paper.uploaded_at.desc()).all()

    return render_template('main/search.html',
        papers      = papers,
        all_tags    = all_tags,
        years       = years,
        departments = departments,
        query       = query,
        sel_dept    = department,
        sel_year    = year,
        sel_tag     = tag_name,
        sel_type    = file_type
    )


# ── Paper detail ───────────────────────────────────────────────────────────
@main.route('/paper/<int:paper_id>')
def paper_detail(paper_id):
    paper = Paper.query.get_or_404(paper_id)
    if not paper.is_approved and (
        not current_user.is_authenticated or not current_user.is_admin
    ):
        flash('This paper is not available.', 'danger')
        return redirect(url_for('main.search'))
    return render_template('main/paper_detail.html', paper=paper)


# ── Download ───────────────────────────────────────────────────────────────
@main.route('/download/<int:paper_id>')
def download(paper_id):
    paper = Paper.query.get_or_404(paper_id)
    if not paper.is_approved and (
        not current_user.is_authenticated or not current_user.is_admin
    ):
        flash('This paper is not available.', 'danger')
        return redirect(url_for('main.search'))

    upload_folder = current_app.config['UPLOAD_FOLDER']

    # Check if file actually exists
    file_path = os.path.join(upload_folder, paper.filename)
    if not os.path.exists(file_path):
        flash('File not found on server. It may have been deleted.', 'danger')
        return redirect(url_for('main.paper_detail', paper_id=paper.id))

    return send_from_directory(
        upload_folder,
        paper.filename,
        as_attachment=True,
        download_name=f"{paper.course_code}_{paper.title}_{paper.year}.pdf"
    )


# ── Upload ─────────────────────────────────────────────────────────────────
@main.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if request.method == 'POST':
        title       = request.form.get('title', '').strip()
        course_code = request.form.get('course_code', '').strip().upper()
        course_name = request.form.get('course_name', '').strip()
        department  = request.form.get('department', '').strip().upper()
        year        = request.form.get('year', '').strip()
        file_type   = request.form.get('file_type', 'Past Paper').strip()
        tags_input  = request.form.get('tags', '').strip()
        file        = request.files.get('file')

        # Validation
        errors = []
        if not title:
            errors.append('Please enter a title.')
        if not course_code:
            errors.append('Please enter the course code.')
        if not course_name:
            errors.append('Please enter the course name.')
        if not department:
            errors.append('Please enter the department.')
        if not year.isdigit() or not (2000 <= int(year) <= 2100):
            errors.append('Please enter a valid year (e.g. 2023).')
        if not file or file.filename == '':
            errors.append('Please select a PDF file.')
        elif not allowed_file(file.filename):
            errors.append('Only PDF files are allowed.')

        if errors:
            for e in errors:
                flash(e, 'danger')
            return redirect(url_for('main.upload'))

        # Save file
        original_name = secure_filename(file.filename)
        unique_name   = f"{uuid.uuid4().hex}_{original_name}"
        save_path     = os.path.join(
                            current_app.config['UPLOAD_FOLDER'], unique_name)
        file.save(save_path)

        # Handle tags
        tag_objects = []
        if tags_input:
            for tag_name in [t.strip().lower() for t in tags_input.split(',') if t.strip()]:
                tag = Tag.query.filter_by(name=tag_name).first()
                if not tag:
                    tag = Tag(name=tag_name)
                    db.session.add(tag)
                tag_objects.append(tag)

        # Save to database
        paper = Paper(
            title       = title,
            filename    = unique_name,
            year        = int(year),
            file_type   = file_type,
            course_code = course_code,
            course_name = course_name,
            department  = department,
            uploader_id = current_user.id,
            is_approved = False
        )
        paper.tags = tag_objects
        db.session.add(paper)
        db.session.commit()

        flash('Uploaded successfully! Waiting for admin approval.', 'success')
        return redirect(url_for('main.home'))

    return render_template('main/upload.html')