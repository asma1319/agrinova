from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import os
import smtplib
from email.message import EmailMessage

def send_email_notification(booking_details):
    try:
        sender_email = "asmac13558@gmail.com"
        app_password = "cbfj gckp ncpw mlhl"
        recipient_email = "asmac13558@gmail.com"
        
        msg = EmailMessage()
        msg['Subject'] = f"New Service Booking: {booking_details['service']}"
        msg['From'] = sender_email
        msg['To'] = recipient_email
        
        content = f"""
        New Booking Alert!
        
        User: {booking_details['user_name']} ({booking_details['user_email']})
        Service: {booking_details['service']}
        Date: {booking_details['date']}
        Notes: {booking_details['notes']}
        
        Please log in to the Agrinova Admin Panel to view details.
        """
        msg.set_content(content)
        
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(sender_email, app_password)
            smtp.send_message(msg)
            print("Email notification sent successfully.")
    except Exception as e:
        print(f"Failed to send email notification: {e}")

def send_status_update_email(user_email, user_name, service, date, status):
    try:
        sender_email = "asmac13558@gmail.com"
        app_password = "cbfj gckp ncpw mlhl"
        
        msg = EmailMessage()
        msg['Subject'] = f"Update: Your Agrinova Booking is {status}"
        msg['From'] = sender_email
        msg['To'] = user_email
        
        emoji = "✅" if status == "Accepted" else "❌"
        
        content = f"""
        Hello {user_name},
        
        Your service booking for '{service}' on {date} has been {status} {emoji}.
        
        If you have any questions, please contact our support team.
        
        Thank you,
        Agrinova Team
        """
        msg.set_content(content)
        
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(sender_email, app_password)
            smtp.send_message(msg)
            print(f"Status update email sent to {user_email}")
    except Exception as e:
        print(f"Failed to send status email: {e}")

def send_welcome_email(user_email, user_name):
    try:
        sender_email = "asmac13558@gmail.com"
        app_password = "cbfj gckp ncpw mlhl"
        
        msg = EmailMessage()
        msg['Subject'] = "Welcome to Agrinova - Smart Offline Village!"
        msg['From'] = sender_email
        msg['To'] = user_email
        
        content = f"""
        Hello {user_name},
        
        Welcome to Agrinova! We are thrilled to have you join our Smart Offline Village community.
        
        With Agrinova, you can:
        - Access our offline-first agriculture tools.
        - Track live weather and crop prices from your Dashboard.
        - Book our advanced drone spraying and machinery repair services.
        
        Log in anytime to get started!
        
        Best Regards,
        The Agrinova Team
        """
        msg.set_content(content)
        
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(sender_email, app_password)
            smtp.send_message(msg)
            print(f"Welcome email sent to {user_email}")
    except Exception as e:
        print(f"Failed to send welcome email: {e}")

def send_emergency_email(user_email, user_name, message):
    try:
        sender_email = "asmac13558@gmail.com"
        app_password = "cbfj gckp ncpw mlhl"
        
        msg = EmailMessage()
        msg['Subject'] = "🚨 EMERGENCY ALERT - IMMEDIATE ACTION REQUIRED 🚨"
        msg['From'] = sender_email
        msg['To'] = sender_email # Send to admin
        
        content = f"""
        🚨 EMERGENCY ALERT 🚨
        
        An emergency alert has been triggered by a user!
        
        User Name: {user_name}
        User Email: {user_email}
        Situation Details: {message}
        
        Please check on the situation immediately!
        """
        msg.set_content(content)
        
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(sender_email, app_password)
            smtp.send_message(msg)
            print(f"Emergency email sent to admin.")
    except Exception as e:
        print(f"Failed to send emergency email: {e}")

app = Flask(__name__)
app.secret_key = 'agrinova_super_secret_key'  # Used for session management

# Database Configuration
db_path = os.environ.get('DATABASE_URL', 'sqlite:///agrinova.db')
if db_path.startswith("postgres://"):
    db_path = db_path.replace("postgres://", "postgresql://", 1)
app.config['SQLALCHEMY_DATABASE_URI'] = db_path
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Contact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100))
    message = db.Column(db.Text, nullable=False)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_email = db.Column(db.String(100), nullable=False)
    user_name = db.Column(db.String(100), nullable=False)
    service = db.Column(db.String(100), nullable=False)
    date = db.Column(db.String(50), nullable=False)
    notes = db.Column(db.Text)
    status = db.Column(db.String(50), default='Pending')

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    user = session.get('user')
    return render_template('index.html', user=user)

@app.route('/submit_contact', methods=['POST'])
def submit_contact():
    try:
        data = request.json
        name = data.get('name')
        email = data.get('email')
        message = data.get('message')

        if not name or not message:
            return jsonify({'success': False, 'message': 'Name and Message are required'}), 400

        new_contact = Contact(name=name, email=email, message=message)
        db.session.add(new_contact)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Thank you! We will get back to you soon.'}), 200
    except Exception as e:
        print(f"Error submitting contact: {e}")
        return jsonify({'success': False, 'message': 'An error occurred while submitting your message.'}), 500

@app.route('/signup', methods=['POST'])
def signup():
    try:
        data = request.json
        name = data.get('name')
        email = data.get('email')
        password = data.get('password')

        if not name or not email or not password:
            return jsonify({'success': False, 'message': 'All fields are required'}), 400

        if User.query.filter_by(email=email).first():
            return jsonify({'success': False, 'message': 'Email already exists'}), 400

        new_user = User(name=name, email=email, password=password)
        db.session.add(new_user)
        db.session.commit()
        
        # Send Welcome Email
        send_welcome_email(email, name)
        
        # Auto-login after signup
        session['user'] = {'name': name, 'email': email}
        return jsonify({'success': True, 'message': 'Account created successfully!'}), 200
    except Exception as e:
        print(f"Error signing up: {e}")
        return jsonify({'success': False, 'message': 'An error occurred during sign up.'}), 500

@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.json
        email = data.get('email')
        password = data.get('password')

        if not email or not password:
            return jsonify({'success': False, 'message': 'Email and password are required'}), 400

        user = User.query.filter_by(email=email, password=password).first()
        if user:
            session['user'] = {'name': user.name, 'email': user.email}
            return jsonify({'success': True, 'message': 'Login successful!', 'name': user.name}), 200
        elif email == 'admin@agrinova.com' and password == 'admin':
            session['user'] = {'name': 'Admin', 'email': email, 'is_admin': True}
            return jsonify({'success': True, 'message': 'Admin login successful!', 'name': 'Admin'}), 200
        else:
            return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
    except Exception as e:
        print(f"Error logging in: {e}")
        return jsonify({'success': False, 'message': 'An error occurred during login.'}), 500

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    user = session.get('user')
    if not user:
        return redirect(url_for('index'))
    return render_template('dashboard.html', user=user)

@app.route('/book_service', methods=['POST'])
def book_service():
    try:
        user = session.get('user')
        if not user:
            return jsonify({'success': False, 'message': 'Must be logged in to book.'}), 401

        data = request.json
        service = data.get('service')
        date = data.get('date')
        notes = data.get('notes', '')

        if not service or not date:
            return jsonify({'success': False, 'message': 'Service and date are required.'}), 400

        new_booking = Booking(
            user_email=user['email'],
            user_name=user['name'],
            service=service,
            date=date,
            notes=notes,
            status='Pending'
        )
        db.session.add(new_booking)
        db.session.commit()
        
        # Trigger email notification
        booking_doc = {
            'user_email': user['email'],
            'user_name': user['name'],
            'service': service,
            'date': date,
            'notes': notes,
            'status': 'Pending'
        }
        send_email_notification(booking_doc)
        
        return jsonify({'success': True, 'message': 'Service booked successfully!'}), 200
    except Exception as e:
        print(f"Error booking: {e}")
        return jsonify({'success': False, 'message': 'An error occurred during booking.'}), 500

@app.route('/admin')
def admin_panel():
    user = session.get('user')
    if not user or not user.get('is_admin'):
        return redirect(url_for('index'))
    return render_template('admin.html', user=user)

@app.route('/api/admin/data')
def admin_data():
    user = session.get('user')
    if not user or not user.get('is_admin'):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
        
    contacts = [{'name': c.name, 'email': c.email, 'message': c.message} for c in Contact.query.all()]
    
    bookings = [{'_id': str(b.id), 'user_name': b.user_name, 'user_email': b.user_email, 'service': b.service, 'date': b.date, 'notes': b.notes, 'status': b.status} for b in Booking.query.all()]
        
    users = [{'name': u.name, 'email': u.email} for u in User.query.all()]
    
    return jsonify({
        'success': True,
        'contacts': contacts,
        'bookings': bookings,
        'users': users
    })

@app.route('/api/admin/update_booking', methods=['POST'])
def update_booking():
    user = session.get('user')
    if not user or not user.get('is_admin'):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
        
    try:
        data = request.json
        booking_id = data.get('id')
        new_status = data.get('status')
        
        if not booking_id or not new_status:
            return jsonify({'success': False, 'message': 'Missing data'}), 400
            
        booking = Booking.query.get(booking_id)
        
        if booking:
            booking.status = new_status
            db.session.commit()
            
            # Send email to the user
            send_status_update_email(
                booking.user_email,
                booking.user_name,
                booking.service,
                booking.date,
                new_status
            )
            return jsonify({'success': True, 'message': f'Booking {new_status}'})
        else:
            return jsonify({'success': False, 'message': 'Booking not found'}), 404
            
    except Exception as e:
        print(f"Error updating booking: {e}")
        return jsonify({'success': False, 'message': 'Server error'}), 500

@app.route('/api/emergency', methods=['POST'])
def handle_emergency():
    try:
        user = session.get('user')
        if not user:
            return jsonify({'success': False, 'message': 'Must be logged in to send SOS.'}), 401
            
        data = request.json
        message = data.get('message', 'No details provided.')
        
        send_emergency_email(user['email'], user['name'], message)
        return jsonify({'success': True, 'message': 'Emergency alert dispatched successfully!'}), 200
    except Exception as e:
        print(f"Error handling emergency: {e}")
        return jsonify({'success': False, 'message': 'Failed to dispatch alert.'}), 500

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_msg = data.get('message', '').lower()
        response = ""

        if 'hello' in user_msg or 'hi' in user_msg:
            response = "Hello! I am Agrinova Bot. How can I assist you today?"
        elif 'agriculture' in user_msg or 'crop' in user_msg or 'farming' in user_msg:
            response = "We offer smart crop management, drone spraying, and high-tech market analysis to maximize your yield. Would you like to know more about a specific service?"
        elif 'repair' in user_msg or 'tractor' in user_msg or 'equipment' in user_msg:
            response = "We provide advanced machinery repairs, including AI-integrated tractor services. You can contact us for immediate assistance."
        elif 'water' in user_msg or 'irrigation' in user_msg:
            response = "Our smart irrigation services use sensor-based water management to ensure your fields are lush and green while conserving water."
        elif 'contact' in user_msg or 'phone' in user_msg or 'location' in user_msg:
            response = "You can reach us at 9392055526 or visit us opposite Reliance Mall, Street No. 29695, Proddutur."
        else:
            response = "I'm a simple bot. I can help with information about our agriculture, repair, irrigation services, or provide our contact details."

        return jsonify({'success': True, 'reply': response}), 200
    except Exception as e:
        print(f"Error in chat: {e}")
        return jsonify({'success': False, 'reply': 'Sorry, I am having trouble understanding right now.'}), 500

@app.route('/service/<service_id>')
def service_detail(service_id):
    services_data = {
        'about': {'title': 'Smart Agriculture Technology', 'content': ['Our futuristic approach integrates smart AI and sensor technology directly into the hands of local farmers. With 26 years of experience, we bring offline-capable technology to manage crops, resources, and machinery without needing constant internet.', 'We believe that modern technology should be accessible to everyone, regardless of their location or internet connectivity. Our offline-first systems ensure that you have access to critical data and insights exactly when you need them.', 'By empowering farmers with knowledge and tools, we aim to uplift the entire village economy and build a sustainable future for agriculture.']},
        'crop': {'title': 'Smart Crop Management', 'content': ['We utilize advanced drone spraying technology and health monitoring systems to ensure maximum crop yield. Our offline sensors analyze soil and crop health daily.', 'Traditional farming methods often rely on guesswork, which can lead to over or under-utilization of resources. Our smart crop management system eliminates this guesswork by providing precise, real-time data about your fields.', 'With targeted application of fertilizers and pesticides using our drones, you can significantly reduce costs and environmental impact while maximizing your harvest.']},
        'machinery': {'title': 'Advanced Machinery', 'content': ['Our AI-integrated tractor services provide precision farming capabilities. We also offer local repair and maintenance for all smart agricultural equipment.', 'Modern farming requires modern tools. Our fleet of advanced machinery is equipped with the latest sensors and AI to automate tasks like plowing, planting, and harvesting with incredible accuracy.', 'We also understand that equipment breakdowns can be costly. That is why our team of expert technicians is always ready to provide rapid, on-site repairs and maintenance, ensuring your operations never miss a beat.']},
        'irrigation': {'title': 'Smart Irrigation', 'content': ['Conserve water and improve yield with our sensor-based water management systems. Automated irrigation ensures your fields are perfectly hydrated based on soil conditions.', 'Water is one of our most precious resources, and efficient irrigation is critical for sustainable farming. Our smart irrigation systems use soil moisture sensors to determine exactly when and how much water your crops need.', 'This targeted approach not only saves water but also prevents over-watering, which can lead to root diseases and nutrient leaching.']},
        'market': {'title': 'Market Assistance', 'content': ['Gain access to high-tech market analysis and accurate weather predictions directly from our offline-capable tablets, helping you sell your produce at the best prices.', 'Knowing when and where to sell your produce is just as important as growing it. Our market assistance tools provide you with up-to-date pricing trends and demand forecasts, empowering you to make informed decisions.', 'Furthermore, our localized, offline weather predictions help you plan your farming activities better, minimizing risks associated with unexpected weather events.']},
        'medical': {'title': 'Medical Emergency Support', 'content': ['Quick offline first-aid guides and emergency medical contacts for immediate assistance.', 'We provide offline access to critical medical information and direct SOS alerts to nearest medical facilities.', 'Your health is our priority. In emergency situations where the internet might be down, our offline medical database can provide immediate life-saving instructions.']},
        'pest': {'title': 'Pest & Disease Outbreak', 'content': ['Immediate action plans and offline solutions to handle sudden pest infestations or crop diseases.', 'Utilize our local offline database to identify pests and apply immediate remedies before further damage occurs.', 'By leveraging advanced AI offline models, our system helps you identify plant diseases instantly with your smartphone camera.']},
        'weather': {'title': 'Extreme Weather Action', 'content': ['Standard operating procedures for extreme weather conditions like floods, droughts, or storms.', 'Prepare and protect your farm with our offline extreme weather action guides and early warning systems.', 'Using localized sensor data, we provide accurate offline weather alerts so you can take protective measures for your crops before disaster strikes.']}
    }
    data = services_data.get(service_id)
    if not data:
        return "Service not found", 404
    return render_template('service_detail.html', title=data['title'], content=data['content'])

if __name__ == '__main__':
    app.run(debug=True, port=5001)
