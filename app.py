from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
from models import db, Member, Meeting, Attendance
from datetime import datetime
import qrcode, os, socket
from io import BytesIO
import base64

app = Flask(__name__)

# Database: dùng PostgreSQL trên Railway, SQLite ở local
DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///diemdanh.db')
if DATABASE_URL.startswith('postgres://'):
    DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)

app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'diemdanh-hop-2024')
db.init_app(app)

def get_base_url():
    """Lấy URL gốc: dùng domain Railway nếu có, còn không dùng IP local"""
    railway_domain = os.environ.get('RAILWAY_PUBLIC_DOMAIN')
    if railway_domain:
        return f"https://{railway_domain}"
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return f"http://{ip}:5000"
    except:
        return "http://localhost:5000"

def generate_meeting_qr_base64(meeting_id, base_url):
    """Tạo QR dưới dạng base64 (không cần lưu file - phù hợp Railway)"""
    url = f"{base_url}/join/{meeting_id}"
    qr = qrcode.QRCode(version=1, box_size=12, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#1a237e", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    b64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    return f"data:image/png;base64,{b64}", url

# ========== ADMIN ==========

@app.route('/')
def index():
    meetings = Meeting.query.order_by(Meeting.date.desc()).all()
    return render_template('admin/index.html', meetings=meetings)

@app.route('/meeting/create', methods=['POST'])
def create_meeting():
    title = request.form.get('title', '').strip()
    date_str = request.form.get('date', '')
    location = request.form.get('location', '').strip()
    if not title or not date_str:
        flash('Vui lòng điền đầy đủ thông tin!', 'error')
        return redirect(url_for('index'))

    Meeting.query.filter_by(status='active').update({'status': 'closed'})
    meeting = Meeting(
        title=title,
        date=datetime.strptime(date_str, '%Y-%m-%dT%H:%M'),
        location=location,
        status='active'
    )
    db.session.add(meeting)
    db.session.flush()

    base_url = get_base_url()
    qr_data, join_url = generate_meeting_qr_base64(meeting.id, base_url)
    meeting.qr_code = qr_data      # lưu base64 vào DB
    meeting.join_url = join_url
    db.session.commit()
    flash(f'Đã tạo cuộc họp: {title}', 'success')
    return redirect(url_for('meeting_dashboard', meeting_id=meeting.id))

@app.route('/meeting/<int:meeting_id>')
def meeting_dashboard(meeting_id):
    meeting = Meeting.query.get_or_404(meeting_id)
    attendances = (Attendance.query
        .filter_by(meeting_id=meeting_id)
        .order_by(Attendance.checked_in_at)
        .all())
    base_url = get_base_url()
    join_url = f"{base_url}/join/{meeting_id}"
    return render_template('admin/meeting.html',
        meeting=meeting,
        attendances=attendances,
        join_url=join_url
    )

@app.route('/meeting/<int:meeting_id>/close', methods=['POST'])
def close_meeting(meeting_id):
    meeting = Meeting.query.get_or_404(meeting_id)
    meeting.status = 'closed'
    db.session.commit()
    flash('Đã kết thúc cuộc họp.', 'info')
    return redirect(url_for('index'))

@app.route('/meeting/<int:meeting_id>/delete-attendance/<int:att_id>', methods=['POST'])
def delete_attendance(meeting_id, att_id):
    att = Attendance.query.get_or_404(att_id)
    db.session.delete(att)
    db.session.commit()
    return redirect(url_for('meeting_dashboard', meeting_id=meeting_id))

@app.route('/api/meeting/<int:meeting_id>/status')
def meeting_status(meeting_id):
    attendances = (Attendance.query
        .filter_by(meeting_id=meeting_id)
        .order_by(Attendance.checked_in_at.desc())
        .all())
    meeting = Meeting.query.get_or_404(meeting_id)
    return jsonify({
        'attended': len(attendances),
        'meeting_status': meeting.status,
        'list': [{
            'name': a.member.name,
            'title': a.member.title or '',
            'unit': a.member.unit or '',
            'time': a.checked_in_at.strftime('%H:%M:%S')
        } for a in attendances]
    })

# ========== USER ==========

@app.route('/join/<int:meeting_id>')
def join_page(meeting_id):
    meeting = Meeting.query.get_or_404(meeting_id)
    return render_template('join.html', meeting=meeting)

@app.route('/join/<int:meeting_id>/submit', methods=['POST'])
def join_submit(meeting_id):
    meeting = Meeting.query.get_or_404(meeting_id)
    name = request.form.get('name', '').strip()
    title = request.form.get('title', '').strip()
    unit = request.form.get('unit', '').strip()

    if not name:
        flash('Vui lòng nhập họ và tên!', 'error')
        return redirect(url_for('join_page', meeting_id=meeting_id))

    if meeting.status != 'active':
        return render_template('join_closed.html', meeting=meeting)

    member = Member.query.filter_by(name=name, unit=unit).first()
    if not member:
        member = Member(name=name, title=title, unit=unit)
        db.session.add(member)
        db.session.flush()

    exists = Attendance.query.filter_by(
        meeting_id=meeting_id, member_id=member.id).first()
    if exists:
        return render_template('join_duplicate.html',
            member=member, meeting=meeting, att=exists)

    record = Attendance(meeting_id=meeting_id, member_id=member.id)
    db.session.add(record)
    db.session.commit()
    return render_template('join_success.html', member=member, meeting=meeting)

if __name__ == '__main__':
    with app.app_context():
        os.makedirs('static/qr', exist_ok=True)
        db.create_all()
        print(f"\n✅ Hệ thống điểm danh khởi động!")
        print(f"📡 Địa chỉ: {get_base_url()}\n")
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
