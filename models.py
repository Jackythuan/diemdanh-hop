from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Member(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    title = db.Column(db.String(100), default='')
    unit = db.Column(db.String(100), default='')
    phone = db.Column(db.String(20), default='')
    created_at = db.Column(db.DateTime, default=datetime.now)

class Meeting(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    date = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(200), default='')
    status = db.Column(db.String(20), default='active')
    qr_code = db.Column(db.Text, default='')       # lưu base64
    join_url = db.Column(db.String(500), default='')
    created_at = db.Column(db.DateTime, default=datetime.now)

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    meeting_id = db.Column(db.Integer, db.ForeignKey('meeting.id'))
    member_id = db.Column(db.Integer, db.ForeignKey('member.id'))
    checked_in_at = db.Column(db.DateTime, default=datetime.now)

    meeting = db.relationship('Meeting', backref='attendances')
    member = db.relationship('Member', backref='attendances')
  
class ExpectedMember(db.Model):  
    id = db.Column(db.Integer, primary_key=True)  
    name = db.Column(db.String(100), nullable=False)  
    title = db.Column(db.String(100), default='')  
    unit = db.Column(db.String(100), default='')  
    phone = db.Column(db.String(20), default='')  
    active = db.Column(db.Boolean, default=True)  
    created_at = db.Column(db.DateTime, default=datetime.now) 
