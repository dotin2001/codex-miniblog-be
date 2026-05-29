from app.extensions import db


class UserAuth(db.Model):
    __tablename__ = "user_auth"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    provider = db.Column(db.String(50), nullable=False)
    oauth_id = db.Column(db.String(255), nullable=True)

    __table_args__ = (
        db.UniqueConstraint("provider", "oauth_id", name="uq_provider_oauth_id"),
    )
