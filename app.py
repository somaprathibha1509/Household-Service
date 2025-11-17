from flask import Flask, render_template, redirect, url_for, request, flash,session
from models import db, Customer, Professional, Service, ServiceRequest
from forms import LoginForm, RegistrationForm
from datetime  import datetime

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///household_services.db'
app.config['SECRET_KEY'] = 'your_secret_key'
app.config['UPLOAD_FOLDER'] = './static/uploads/'

db.init_app(app)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data

        # Check if the user is an admin (fixed credentials)
        if username == 'manii1346' and password == '1346':  
            session['user_id'] = 'admin'  
            session['user_type'] = 'admin'  # These two lines check whether the enterd user is admin or not
            flash('Welcome back Admin')
            return redirect(url_for('admin_dashboard'))

        # Checking if the user is a customer
        customer = Customer.query.filter_by(username=username, password=password).first()
        if customer:
            session['user_id'] = customer.cust_id
            session['user_type'] = 'customer'
            flash('Login successful!')
            return redirect(url_for('customer_dashboard'))

        # Checking if the user is a professional
        professional = Professional.query.filter_by(username=username, password=password).first()
        if professional:
            session['user_id'] = professional.prof_id
            session['user_type'] = 'professional'
            flash('Login successful!')
            return redirect(url_for('professional_dashboard'))

        flash('Enter correct details')  # Show a failure message if credentials are invalid

    return render_template('login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        user_type = form.user_type.data
        name = form.name.data
        username = form.username.data
        password = form.password.data
        address = form.address.data
        pincode = form.pincode.data

        if user_type == 'Customer':
            new_customer = Customer(
                name=name,
                username=username,
                password=password,
                address=address,
                pincode=pincode
            )
            db.session.add(new_customer)
            db.session.commit()
            flash('Customer registered successfully')
            return redirect(url_for('login'))

        elif user_type == 'Professional':
            # Save resume file (if applicable)
            resume_file = request.files.get('resume')
            if resume_file:
                resume_path = f"{app.config['UPLOAD_FOLDER']}/{resume_file.filename}"
                resume_file.save(resume_path)

            new_professional = Professional(
                name=name,
                username=username,
                password=password,
                address=address,
                pincode=pincode,
                service_type_id=None,  # Service will be selected later
                experience=0  # Initialize experience as 0 or provide a field
            )
            db.session.add(new_professional)
            db.session.commit()
            flash('Registration as Professional is done wait unitl admin accepts you')
            return redirect(url_for('login'))

        else:
            flash('Select in Between  given role')
    return render_template('register.html', form=form)

#admin functionalities
@app.route('/admin_dashboard', methods=['GET', 'POST'])
def admin_dashboard():
    services = Service.query.all()
    professionals = Professional.query.all()
    customers = Customer.query.all()

    return render_template('admin_dashboard.html',
        services=services,
        professionals=professionals,
        customers=customers
    )

@app.route('/admin/add_service', methods=['POST'])
def add_service():
    name = request.form.get('name')
    base_price = request.form.get('base_price')
    time_required = request.form.get('time_required')
    description = request.form.get('description')

    new_service = Service(
        name=name,
        base_price=base_price,
        time_required=time_required,
        description=description
    )
    db.session.add(new_service)
    db.session.commit()
    flash('Service added successfully!')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete_service/<int:service_id>', methods=['POST'])
def delete_service(service_id):
    service = Service.query.get(service_id)
    if service:
        db.session.delete(service)
        db.session.commit()
        flash('Service deleted successfully!')
    else:
        flash('Service not found!')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/approve_professional/<int:prof_id>', methods=['POST'])
def approve_professional(prof_id):
    professional = Professional.query.get(prof_id)
    if professional:
        professional.service_type_id = request.form.get('service_type_id')
        db.session.commit()
        flash('Professional approved successfully!')
    else:
        flash('Professional not found!')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/block_user/<string:user_type>/<int:user_id>', methods=['POST'])
def block_user(user_type, user_id):
    if user_type == 'Customer':
        user = Customer.query.get(user_id)
    elif user_type == 'Professional':
        user = Professional.query.get(user_id)
    else:
        flash('Invalid user type!')
        return redirect(url_for('admin_dashboard'))

    if user:
        db.session.delete(user)
        db.session.commit()
        flash(f'{user_type} blocked successfully!')
    else:
        flash('User not found!')
    return redirect(url_for('admin_dashboard'))

# route to edit service
@app.route('/admin/edit_service/<int:service_id>', methods=['GET', 'POST'])
def edit_service(service_id):
    service = Service.query.get_or_404(service_id)

    if request.method == 'POST':
        # Get the data from the form
        name = request.form.get('name')
        base_price = request.form.get('base_price')
        time_required = request.form.get('time_required')
        description = request.form.get('description')

        # Check if any field is missing
        if not name or not base_price or not time_required or not description:
            flash('Please fill in all required fields.', 'danger')
            return render_template('edit_service.html', service=service)

        # Update the service fields
        service.name = name
        service.base_price = float(base_price)  # Ensure it's a float
        service.time_required = float(time_required)  # Ensure it's a float
        service.description = description

        try:
            db.session.commit()
            flash('Service updated successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f"Error updating service: {e}", 'danger')

        return redirect(url_for('admin_dashboard'))

    return render_template('edit_service.html', service=service)

#Seacrh Users
@app.route('/admin/search_users', methods=['GET'])
def search_users():
    query = request.args.get('query')
    professionals = Professional.query.filter(Professional.name.ilike(f"%{query}%") | Professional.username.ilike(f"%{query}%")).all()
    customers = Customer.query.filter(Customer.name.ilike(f"%{query}%") | Customer.username.ilike(f"%{query}%")).all()
    return render_template('admin_dashboard.html', professionals=professionals, customers=customers)

#customer functionalites
@app.route('/customer_dashboard')
def customer_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))  # Redirect to login if not logged in
    
    customer_id = session['user_id']
    services = Service.query.all()
    service_requests = ServiceRequest.query.filter_by(cust_id=customer_id).all()
    
    for request in service_requests:
        request.service_name = request.service_id # Get the service name from the Service model
        request.date_of_completion = request.date_of_completion   # Handle None values

    return render_template('customer_dashboard.html', services=services, service_requests=service_requests)

@app.route('/customer/request_service', methods=['GET', 'POST'])
def request_service():
    if 'user_id' not in session:
        return redirect(url_for('login'))  # Redirect to login if not logged in

    customer_id = session['user_id']
    services = Service.query.all()  # Get all available services

    if request.method == 'POST':
        service_id = request.form['service_id']
        remarks = request.form['remarks']
        service_request = ServiceRequest(
            cust_id=customer_id,
            service_id=service_id,
            status='requested',
            remarks=remarks,
            date_of_request=datetime.now()
        )
        db.session.add(service_request)
        db.session.commit()
        flash('Service requested successfully!', 'success')
        return redirect(url_for('customer_dashboard'))

    return render_template('request_service.html', services=services)

@app.route('/customer/delete_request/<int:request_id>', methods=['POST'])
def delete_service_request(request_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_type = session.get('user_type')  # E.g., 'customer' or 'professional'
    service_request = ServiceRequest.query.get(request_id)

    if not service_request or service_request.cust_id != session['user_id']:
        flash('Unauthorized action.', 'danger')
        return redirect(url_for(f'{user_type}_dashboard'))

    db.session.delete(service_request)
    db.session.commit()

    flash('Service request deleted.', 'success')
    return redirect(url_for(f'{user_type}_dashboard'))

@app.route('/mark_service_completed/<int:request_id>', methods=['POST'])
def mark_service_completed(request_id):
    # Fetch the service request from the database using the ID
    service_request = ServiceRequest.query.get(request_id)
    
    if service_request:
        # Ensure that only a service in 'accepted' state can be marked as 'completed'
        if service_request.status == 'accepted':
            service_request.status = 'completed'
            service_request.date_of_completion = datetime.now()  # Set the current datetime as completion time
            db.session.commit()
            flash('Service marked as completed!', 'success')
        else:
            flash('Error: The service request has not been accepted yet!', 'danger')
    else:
        flash('Service request not found!', 'danger')
    
    # Redirect to customer dashboard or the appropriate page
    return redirect(url_for('customer_dashboard'))

#professional functionalities

@app.route('/professional_dashboard', methods=['GET'])
def professional_dashboard():
    if 'user_id' not in session :
        return redirect(url_for('login'))

    professional_id = session['user_id']
    service_requests = ServiceRequest.query.filter(
        (ServiceRequest.prof_id == None) |  # Show unassigned requests
        (ServiceRequest.prof_id == professional_id)  # Or requests assigned to the logged-in professional
    ).all()
    service_requests = ServiceRequest.query.filter_by(prof_id=professional_id).all()
    return render_template('professional_dashboard.html', service_requests=service_requests)

@app.route('/professional/accept_request/<int:request_id>', methods=['POST'])
def accept_service_request(request_id):
    if 'user_id' not in session or session.get('user_type') != 'professional':
        flash("Unauthorized action!", "danger")
        return redirect(url_for('login'))

    service_request = ServiceRequest.query.get(request_id)
    if service_request and service_request.status == 'requested':
        service_request.status = 'accepted'
        service_request.date_of_completion = datetime.now() 
        service_request.prof_id = session['user_id']  # Assign logged-in professional ID
        db.session.commit()
        flash("Service request accepted!", "success")
    else:
        flash("Service request not found or already processed!", "danger")

    # Redirect professionals back to their dashboard
    return redirect(url_for('professional_dashboard'))

#seacrh services
@app.route('/search_services', methods=['GET'])
def search_services():
    query = request.args.get('query')
    results = Service.query.filter(Service.name.ilike(f"%{query}%") | Service.description.ilike(f"%{query}%")).all()
    return render_template('service_list.html', services=results)

@app.route('/logout')
def logout():
    session.pop('user_id', None)    
    session.pop('user_type', None)  
    flash('Logged out successfully!')
    return redirect(url_for('login'))   


if __name__ == '__main__':
    with app.app_context():
       db.create_all()
    app.run(debug=True)
