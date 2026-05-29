from app.extensions import db


class User(db.Model):
    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    user_name = db.Column(db.String(150), nullable=False)
    avt_img = db.Column(db.String(255))
    role = db.Column(db.String(150), nullable=False, default="user")
    description = db.Column(db.String(250))

    blogs = db.relationship("Blog", backref="user", cascade="all, delete-orphan")
    comments = db.relationship("Comment", backref="user", cascade="all, delete-orphan")
    auths = db.relationship("UserAuth", backref="user", cascade="all, delete-orphan")
    refresh_tokens = db.relationship(
        "RefreshToken",
        backref="user",
        cascade="all, delete-orphan",
    )
