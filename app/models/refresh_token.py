from app.extensions import db


class RefreshToken(db.Model):
    __tablename__ = "refresh_token"

    id = db.Column(db.Integer, primary_key=True)
    jti = db.Column(db.String(1000), nullable=False, unique=True)
    refresh_token = db.Column(db.String(1000), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    is_revoke = db.Column(db.Boolean, default=False, nullable=False)
