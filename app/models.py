from app import db, login_manager
from flask_login import UserMixin
from datetime import datetime

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Many-to-many link between Paper and Tag
paper_tags = db.Table('paper_tags',
    db.Column('paper_id', db.Integer, db.ForeignKey('paper.id'), primary_key=True),
    db.Column('tag_id',   db.Integer, db.ForeignKey('tag.id'),   primary_key=True)
)

# ── User ───────────────────────────────────────────────────────────────────
class User(db.Model, UserMixin):
    id         = db.Column(db.Integer, primary_key=True)
    username   = db.Column(db.String(80),  unique=True, nullable=False)
    email      = db.Column(db.String(120), unique=True, nullable=False)
    password   = db.Column(db.String(60),  nullable=False)
    is_admin   = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    papers  = db.relationship('Paper',  backref='uploader', lazy=True)
    ratings = db.relationship('Rating', backref='user',     lazy=True)

    def __repr__(self):
        return f"User('{self.username}', '{self.email}')"

# ── Tag ────────────────────────────────────────────────────────────────────
class Tag(db.Model):
    id   = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)

    def __repr__(self):
        return f"Tag('{self.name}')"

# ── Paper ──────────────────────────────────────────────────────────────────
class Paper(db.Model):
    id          = db.Column(db.Integer, primary_key=True)
    title       = db.Column(db.String(200), nullable=False)
    filename    = db.Column(db.String(300), nullable=False)
    year        = db.Column(db.Integer,     nullable=False)
    file_type   = db.Column(db.String(20),  nullable=False, default='Past Paper')
                                            # 'Past Paper' or 'Note'
    course_code = db.Column(db.String(20),  nullable=False)
                                            # e.g. CSE220
    course_name = db.Column(db.String(120), nullable=False)
                                            # e.g. Data Structures
    department  = db.Column(db.String(100), nullable=False)
                                            # e.g. CSE
    is_approved = db.Column(db.Boolean,  default=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    uploader_id = db.Column(db.Integer,  db.ForeignKey('user.id'), nullable=False)

    tags    = db.relationship('Tag',    secondary=paper_tags,
                              backref='papers', lazy=True)
    ratings = db.relationship('Rating', backref='paper', lazy=True)

    def average_rating(self):
        if not self.ratings:
            return 0
        return round(sum(r.value for r in self.ratings) / len(self.ratings), 1)

    def __repr__(self):
        return f"Paper('{self.title}', '{self.course_code}', '{self.year}')"

# ── Rating ─────────────────────────────────────────────────────────────────
class Rating(db.Model):
    id       = db.Column(db.Integer, primary_key=True)
    value    = db.Column(db.Integer, nullable=False)
    user_id  = db.Column(db.Integer, db.ForeignKey('user.id'),  nullable=False)
    paper_id = db.Column(db.Integer, db.ForeignKey('paper.id'), nullable=False)

    def __repr__(self):
        return f"Rating('{self.value}', user={self.user_id}, paper={self.paper_id})"