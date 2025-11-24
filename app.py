### Vehicle Maintenance Tracker Application ###
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import date, datetime




app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///vehicles.db'
db = SQLAlchemy(app)




### Classes for database models ###

# Vehicle model to store vehicle information
class Vehicle(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    year = db.Column(db.String(4), nullable=False)
    make = db.Column(db.String(50), nullable=False)
    model = db.Column(db.String(50), nullable=False)
    maintenance_records = db.relationship('MaintenanceRecord', backref='vehicle', lazy=True)

# MaintenanceRecord model to store maintenance entries for vehicles
class MaintenanceRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicle.id'), nullable=False)
    maint_date = db.Column(db.Date, nullable=False)
    mileage = db.Column(db.String(20), nullable=False)
    description = db.Column(db.Text, nullable=False)
    
    
    

#Home page route of the maintenance tracker app   
@app.route('/')
def home():
    return render_template('home.html')




@app.route('/add-vehicle', methods=['GET', 'POST'])
def add_vehicle():
        if request.method == 'POST':
            year = request.form['year']
            make = request.form['make']
            model = request.form['model']
            
            vehicle = Vehicle(year=year, make=make, model=model)
            db.session.add(vehicle)
            db.session.commit()
            
            return redirect(url_for("new_vehicle_added", make=make, model=model))
            
        return render_template('add_vehicle.html')
        
        
        
        
@app.route('/new-vehicle-added')
def new_vehicle_added():
    make = request.args.get("make")
    model = request.args.get("model")
    return render_template('new_vehicle_added.html', make=make, model=model)
    
    
    
    
@app.route('/vehicle/<int:id>/maintenance', methods=['GET', 'POST'])
def vehicle_maintenance(id):
    vehicle = Vehicle.query.get_or_404(id)
    records = MaintenanceRecord.query.filter_by(vehicle_id=id).order_by(MaintenanceRecord.maint_date.desc()).all()
        
    if request.method == 'POST':
        date_str = request.form['maint_date']
        maint_date = datetime.strptime(date_str, '%Y-%m-%d').date()

        mileage = request.form['mileage']
        description = request.form['description']

        record = MaintenanceRecord(
            vehicle_id=id,
            maint_date=maint_date,
            mileage=mileage,
            description=description
            )
        db.session.add(record)
        db.session.commit()
        
        return redirect(url_for('vehicle_maintenance', id=id))
        
    return render_template('vehicle_maintenance.html', vehicle=vehicle, records=records)
    
    
    
    
@app.route('/view-vehicles')
def view_vehicles():
    vehicles = Vehicle.query.all()
    return render_template('view_vehicles.html', vehicles=vehicles)




#Route for editing saved vehicles 
@app.route('/vehicle/<int:id>/edit', methods = ['GET', 'POST'])
def edit_vehicle(id):
    vehicle = Vehicle.query.get_or_404(id)
    if request.method == 'POST':
        vehicle.year = request.form['year']
        vehicle.make = request.form['make']
        vehicle.model = request.form['model']
        db.session.commit()
        return redirect(url_for('view_vehicles'))
    return render_template('edit_vehicle.html', vehicle=vehicle)




#Route for deleting saved vehicles
@app.route('/vehicle/<int:id>/delete', methods=['POST'])
def delete_vehicle(id):
    vehicle = Vehicle.query.get_or_404(id)
    db.session.delete(vehicle)
    db.session.commit()
    return redirect(url_for('view_vehicles'))




#Route for editing vehicle maintenance entries
@app.route('/record/<int:record_id>/edit', methods=['GET', 'POST'])
def edit_entry(record_id):
    record = MaintenanceRecord.query.get_or_404(record_id)

    if request.method == 'POST':
        #Parse form fields
        date_str = request.form['maint_date']
        record.maint_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        record.mileage = request.form['mileage']
        record.description = request.form['description']

        db.session.commit()
        return redirect(url_for('vehicle_maintenance', id=record.vehicle_id))
    
    return render_template('edit_record.html', record=record)




#Route for deleting vehicle maintenance entries
@app.route('/record/<int:record_id>/delete', methods=['POST'])
def delete_entry(record_id):
    record = MaintenanceRecord.query.get_or_404(record_id)
    vehicle_id = record.vehicle_id
    db.session.delete(record)
    db.session.commit()
    return redirect(url_for('vehicle_maintenance', id=vehicle_id))




if __name__ == '__main__':
    #with app.app_context():
    #    db.create_all()
    app.run(debug=True)