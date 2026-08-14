from .extensions import db
from flask_login import UserMixin
from datetime import datetime, timezone, timedelta

IST = timezone(timedelta(hours=5, minutes=30))


def ist_now():
    return datetime.now(IST)


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

    balance = db.Column(db.Float, default=0.0, nullable=False)

    transactions = db.relationship(
        'Transaction',
        foreign_keys='Transaction.user_id',
        backref='user',
        lazy=True
    )


class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    amount = db.Column(db.Float, nullable=False)
    type = db.Column(db.String(20), nullable=False)  # deposit, withdraw, transfer, received
    timestamp = db.Column(db.DateTime, default=ist_now)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False
    )

    # Transfer/received transactions ke liye — kis user se related hai
    receiver_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=True
    )

    receiver = db.relationship(
        'User',
        foreign_keys=[receiver_id]
    )
