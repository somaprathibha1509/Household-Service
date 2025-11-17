from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Customer(db.Model):
    cust_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(80), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    address = db.Column(db.Text, nullable=False)
    pincode = db.Column(db.String(6), nullable=False)

class Service(db.Model):
    service_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    base_price = db.Column(db.Float, nullable=False)
    time_required = db.Column(db.String(80), nullable=False)
    description = db.Column(db.Text, nullable=False)
    
class Professional(db.Model):
    prof_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(80), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    address = db.Column(db.Text, nullable=False)
    service_type_id = db.Column(db.Integer, db.ForeignKey('service.service_id'))
    experience = db.Column(db.Integer, nullable=False)
    pincode = db.Column(db.String(6), nullable=False)

class ServiceRequest(db.Model):
    service_request_id = db.Column(db.Integer, primary_key=True)
    service_id = db.Column(db.Integer, db.ForeignKey('service.service_id'),nullable=False)
    cust_id = db.Column(db.Integer, db.ForeignKey('customer.cust_id'),nullable=False)
    prof_id = db.Column(db.Integer, db.ForeignKey('professional.prof_id'),nullable=False)
    date_of_request = db.Column(db.Date, nullable=False)
    date_of_completion = db.Column(db.DateTime)
    status = db.Column(db.String(20), nullable=False)
    remarks = db.Column(db.Text)

    # Relationships
    service = db.relationship('Service', backref=db.backref('requests', lazy=True))
    customer = db.relationship('Customer', backref=db.backref('service_requests', lazy=True))
    professional = db.relationship('Professional', backref=db.backref('service_requests', lazy=True))
   

