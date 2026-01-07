from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key' # Change this to a random secret key
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blood_donation.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    
    # Relationship to Donor (one-to-one)
    donor = db.relationship('Donor', backref='user', uselist=False)
    # Relationship to Hospital (one-to-one)
    hospital = db.relationship('Hospital', backref='user', uselist=False)

class Donor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)
    blood_group = db.Column(db.String(5), nullable=False)
    district = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    last_donation_date = db.Column(db.Date, nullable=True)
    availability = db.Column(db.Boolean, default=True)

class Hospital(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    district = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    # Could add location, license_number, etc.

class BloodStock(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hospital_id = db.Column(db.Integer, db.ForeignKey('hospital.id'), nullable=False)
    blood_group = db.Column(db.String(5), nullable=False)
    units = db.Column(db.Integer, default=0)
    
    # Relationship to access details easily
    hospital = db.relationship('Hospital', backref=db.backref('stocks', lazy=True))

class EmergencyRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(100), nullable=False)
    blood_group = db.Column(db.String(5), nullable=False)
    units_needed = db.Column(db.Integer, nullable=False)
    hospital = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    contact_person = db.Column(db.String(100), nullable=False)
    contact_number = db.Column(db.String(15), nullable=False)
    date_requested = db.Column(db.DateTime, default=datetime.utcnow)
    date_of_need = db.Column(db.Date, nullable=True) # New field
    status = db.Column(db.String(20), default='Pending') # Pending, Fulfilled
    
    # Extra fields can be added or stored in specific columns
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    emergency_type = db.Column(db.String(50))
    message = db.Column(db.Text)

class Camp(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    district = db.Column(db.String(50))
    date = db.Column(db.Date, nullable=False)
    time = db.Column(db.String(20))
    organizer = db.Column(db.String(100), nullable=False)
    contact = db.Column(db.String(15))
    description = db.Column(db.Text)

class Volunteer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    district = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    email = db.Column(db.String(100))
    interest = db.Column(db.Text)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes

@app.route('/')
def index():
    today = datetime.today().date()
    # Filter: Status Pending AND (Date of Need is None OR Date of Need >= Today)
    emergency_requests = EmergencyRequest.query.filter(
        EmergencyRequest.status == 'Pending',
        (EmergencyRequest.date_of_need == None) | (EmergencyRequest.date_of_need >= today)
    ).order_by(EmergencyRequest.date_requested.desc()).limit(5).all()
    
    # Aggregate global blood stock
    stock_data = db.session.query(
        BloodStock.blood_group, 
        db.func.sum(BloodStock.units).label('total_units')
    ).group_by(BloodStock.blood_group).all()
    
    # Store in a list of objects or dicts for the template
    # The template expects 'blood_stock' iterable with .blood_group and .units, similar to before
    # We can create simple objects or just pass a dict if we update template. 
    # Let's create a list of dicts that mimic the object structure for compatibility or simplicity
    blood_stock = [{'blood_group': item.blood_group, 'units': item.total_units} for item in stock_data]

    # Ensure all groups are present for display
    start_groups = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
    existing_groups = [b['blood_group'] for b in blood_stock]
    for g in start_groups:
        if g not in existing_groups:
             blood_stock.append({'blood_group': g, 'units': 0})
    
    # Sort for consistent display
    # (Optional, but nice)
        
    return render_template('index.html', requests=emergency_requests, blood_stock=blood_stock)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        try:
            name = request.form.get('name')
            email = request.form.get('email')
            password = request.form.get('password')
            confirm_password = request.form.get('confirm_password')
            age = request.form.get('age')
            gender = request.form.get('gender')
            blood_group = request.form.get('blood_group')
            phone = request.form.get('phone')
            address = request.form.get('address') # Maps to district/location

            if password != confirm_password:
                flash('Passwords do not match!', 'error')
                return redirect(url_for('register'))

            existing_user = User.query.filter_by(email=email).first()
            if existing_user:
                flash('Email already registered!', 'error')
                return redirect(url_for('register'))

            hashed_password = generate_password_hash(password, method='scrypt')
            new_user = User(email=email, password=hashed_password, name=name)
            db.session.add(new_user)
            db.session.commit()

            # Create Donor Profile
            new_donor = Donor(
                user_id=new_user.id,
                blood_group=blood_group,
                district=address, # Using address field for district/location
                phone=phone,
                availability=True
            )
            db.session.add(new_donor)
            db.session.commit()

            flash('Registration Successful! Please Login.', 'success')
            return redirect(url_for('login'))

        except Exception as e:
            db.session.rollback()
            flash(f'Registration failed: {str(e)}', 'error')
            return redirect(url_for('register'))
    return render_template('donorregister.html')

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

@app.route('/update_availability', methods=['POST'])
@login_required
def update_availability():
    status = request.form.get('status')
    last_donation_str = request.form.get('last_donation_date')
    
    donor = current_user.donor
    
    if status == 'unavailable':
        donor.availability = False
        flash('You are now marked as unavailable.', 'warning')
    
    elif status == 'available':
        # Check eligibility based on last donation date if provided
        if last_donation_str:
            last_date = datetime.strptime(last_donation_str, '%Y-%m-%d').date()
            donor.last_donation_date = last_date
            
            # 3 months (approx 90 days) rule
            delta = (datetime.today().date() - last_date).days
            if delta < 90:
                donor.availability = False
                flash(f'You donated {delta} days ago. You must wait 90 days between donations.', 'error')
            else:
                donor.availability = True
                flash('You are now marked as available to donate!', 'success')
        else:
            # If no date provided, just set to available (assuming they know the rules or haven't donated recently)
            # OR we could check the EXISTING last_donation_date if we had one stored.
            if donor.last_donation_date:
                 delta = (datetime.today().date() - donor.last_donation_date).days
                 if delta < 90:
                      flash(f'Based on your last donation ({delta} days ago), you cannot mark yourself as available yet.', 'error')
                      donor.availability = False
                 else:
                      donor.availability = True
                      flash('You are now marked as available to donate!', 'success')
            else:
                donor.availability = True
                flash('You are now marked as available to donate!', 'success')
                
    db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash('Logged in successfully!', 'success')
            return redirect(url_for('dashboard')) # Redirect to dashboard instead of index
        else:
            flash('Login Unsuccessful. Please check email and password', 'error')
            return redirect(url_for('login'))
    return render_template('donorlogin.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/availability', methods=['GET', 'POST'])
def availability():
    selected_district = request.args.get('district')
    
    query = db.session.query(
        BloodStock.blood_group, 
        db.func.sum(BloodStock.units).label('total_units')
    ).join(Hospital, BloodStock.hospital_id == Hospital.id)
    
    if selected_district:
        # Case-insensitive filtering
        query = query.filter(db.func.lower(Hospital.district) == selected_district.lower().strip())
        
    stock_data = query.group_by(BloodStock.blood_group).all()
    
    # Convert to dictionary for easy access in template or ensure all groups present
    stock_dict = {item.blood_group: item.total_units for item in stock_data}
    
    # Get all distinct districts for dropdown
    # Hardcoded list of Kerala districts to ensure all are visible
    districts = [
        'Thiruvananthapuram', 'Kollam', 'Pathanamthitta', 'Alappuzha', 
        'Kottayam', 'Idukki', 'Ernakulam', 'Thrissur', 'Palakkad', 
        'Malappuram', 'Kozhikode', 'Wayanad', 'Kannur', 'Kasaragod'
    ]
    
    return render_template('bloodavailability.html', stock_dict=stock_dict, districts=districts, selected_district=selected_district)

@app.route('/donors')
def donors():
    # Only show available donors
    donors_list = Donor.query.filter_by(availability=True).all()
    return render_template('donordetails.html', donors=donors_list)

@app.route('/request_blood', methods=['GET', 'POST'])
def request_blood():
    if request.method == 'POST':
        try:
            patient_name = request.form.get('patientName')
            blood_group = request.form.get('bloodGroup')
            units_needed = request.form.get('amountRequired')
            contact_number = request.form.get('contactNumber')
            contact_person = request.form.get('bystanderName')
            hospital = request.form.get('hospital')
            location = request.form.get('location')
            age = request.form.get('age')
            gender = request.form.get('gender')
            emergency_type = request.form.get('emergencyType')
            message = request.form.get('message')
            date_of_need_str = request.form.get('dateOfNeed')
            
            date_of_need = None
            if date_of_need_str:
                 date_of_need = datetime.strptime(date_of_need_str, '%Y-%m-%d').date()

            # Simple validation
            if not all([patient_name, blood_group, units_needed, contact_number, hospital]):
                flash('Please fill in all required fields.', 'error')
                return redirect(url_for('request_blood'))

            new_req = EmergencyRequest(
                patient_name=patient_name,
                blood_group=blood_group,
                units_needed=int(units_needed),
                hospital=hospital,
                location=location if location else hospital, # Fallback
                contact_person=contact_person,
                contact_number=contact_number,
                age=int(age) if age else None,
                gender=gender,
                emergency_type=emergency_type,
                message=message,
                date_of_need=date_of_need
            )
            db.session.add(new_req)
            db.session.commit()
            flash('Emergency Request Submitted Successfully!', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error submitting request: {str(e)}', 'error')
            return redirect(url_for('request_blood'))
            
    return render_template('emergencyrequest.html')

@app.route('/camps', methods=['GET', 'POST'])
def camps():
    if request.method == 'POST':
        try:
            organizer = request.form.get('organization')
            date_str = request.form.get('date')
            location = request.form.get('location')
            district = request.form.get('district')
            description = request.form.get('description')
            
            camp_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            
            # Using defaults for missing fields in form
            new_camp = Camp(
                name=f"Camp by {organizer}", # Default name
                location=location,
                district=district,
                date=camp_date,
                time='9:00 AM', # Default time
                organizer=organizer,
                description=description,
                contact='N/A' # Default contact
            )
            db.session.add(new_camp)
            db.session.commit()
            flash('Camp Registered Successfully!', 'success')
            return redirect(url_for('camps'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error registering camp: {str(e)}', 'error')

    today = datetime.today().date()
    # Filter for camps that are today or in the future.
    # Camps from yesterday and before will definitely be excluded.
    upcoming_camps = Camp.query.filter(Camp.date >= today).order_by(Camp.date).all()
    return render_template('camps.html', camps=upcoming_camps)

@app.route('/volunteers', methods=['GET', 'POST'])
def volunteers():
    if request.method == 'POST':
        try:
            name = request.form.get('name')
            contact = request.form.get('contact')
            email = request.form.get('email')
            district = request.form.get('district')
            interest = request.form.get('interest')
            
            new_volunteer = Volunteer(
                name=name,
                phone=contact,
                email=email,
                district=district,
                interest=interest
            )
            db.session.add(new_volunteer)
            db.session.commit()
            flash('Volunteer Registered Successfully!', 'success')
            return redirect(url_for('volunteers'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error registering volunteer: {str(e)}', 'error')
            
    volunteers_list = Volunteer.query.all()
    return render_template('volunteers.html', volunteers=volunteers_list)

# --- Hospital Routes ---

@app.route('/hospital/register', methods=['GET', 'POST'])
def hospital_register():
    if request.method == 'POST':
        try:
            name = request.form.get('name')
            email = request.form.get('email')
            password = request.form.get('password')
            district = request.form.get('district')
            phone = request.form.get('phone')

            if User.query.filter_by(email=email).first():
                flash('Email already registered!', 'error')
                return redirect(url_for('hospital_register'))

            hashed_password = generate_password_hash(password, method='scrypt')
            new_user = User(email=email, password=hashed_password, name=name, is_admin=False) # is_admin False for now, or true if hospitals are admins
            db.session.add(new_user)
            db.session.commit()

            new_hospital = Hospital(
                user_id=new_user.id,
                name=name,
                district=district,
                phone=phone
            )
            db.session.add(new_hospital)
            db.session.flush() # Ensure ID is generated
            
            # Initialize empty stock for this hospital
            groups = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
            for g in groups:
                db.session.add(BloodStock(hospital_id=new_hospital.id, blood_group=g, units=0))
            
            db.session.commit()

            flash('Hospital Registered Successfully!', 'success')
            return redirect(url_for('hospital_login'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {str(e)}', 'error')
            
    return render_template('hospital_register.html')

@app.route('/hospital/login', methods=['GET', 'POST'])
def hospital_login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            if user.hospital:
                login_user(user)
                return redirect(url_for('hospital_dashboard'))
            else:
                 flash('This account is not a Hospital account.', 'error')
        else:
            flash('Invalid credentials.', 'error')
            
    return render_template('hospital_login.html')

@app.route('/hospital/dashboard', methods=['GET', 'POST'])
@login_required
def hospital_dashboard():
    if not current_user.hospital:
        return redirect(url_for('index'))
        
    hospital = current_user.hospital
    
    if request.method == 'POST':
        # Update stock logic
        for key, value in request.form.items():
            if key.startswith('stock_'):
                group = key.replace('stock_', '').replace('_', '+') if 'plus' in key else key.replace('stock_', '').replace('_', '-') # simple parsing, cleaner way below
                # Actually, easier to use known groups
                pass
        
        # Cleaner update loop
        groups = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
        for g in groups:
            # handle safe name for html input e.g. A+ -> A_plus or just match by ID if we listed them 
            # simplest is to look up by composite key
            stock_item = BloodStock.query.filter_by(hospital_id=hospital.id, blood_group=g).first()
            if stock_item:
                 # form name mechanism: stock_A+, stock_A-
                 new_units = request.form.get(f'stock_{g}')
                 if new_units is not None:
                     stock_item.units = int(new_units)
        
        db.session.commit()
        flash('Stock updated successfully!', 'success')
    
    stocks = BloodStock.query.filter_by(hospital_id=hospital.id).all()
    # Ensure ordered list for display
    # we can sort python side
    return render_template('hospital_dashboard.html', hospital=hospital, stocks=stocks)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
