
from flask import Flask, render_template, request, redirect, url_for

vehicle_list = []

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('home.html')
    
    
    
    
@app.route('/add-vehicle', methods=['GET', 'POST'])
def add_vehicle():
        if request.method == 'POST':
            year = request.form['year']
            make = request.form['make']
            model = request.form['model']
            
            vehicle = {
                'id': len(vehicle_list) + 1,
                'year': year,
                'make': make,
                'model': model,
                'maintenance_records': []
                }
            vehicle_list.append(vehicle)
            
            #print(f"New vehicle added: {year}, {make}, {model}")
            #return f"<h3>Your {make} {model} was added successfully!</h3><a href='/add-vehicle'>Add another</a>"
            return redirect(url_for("new_vehicle_added", make=make, model=model))
            
        return render_template('add_vehicle.html')
        
        
        
        
@app.route('/new-vehicle-added')
def new_vehicle_added():
    make = request.args.get("make")
    model = request.args.get("model")
    return render_template('new_vehicle_added.html', make=make, model=model)
    
    
    
    
@app.route('/vehicle/<int:id>/maintenance', methods=['GET', 'POST'])
def vehicle_maintenance(id):
    vehicle = next((v for v in vehicle_list if v['id'] == id), None)
    if not vehicle:
        return "Vehicle not found", 404
        
    if request.method == 'POST':
        entry = {
            'mileage': request.form['mileage'],
            'description': request.form['description']
        }
        vehicle['maintenance_records'].append(entry)
        return redirect(url_for('vehicle_maintenance', id=id))
        
    return render_template('vehicle_maintenance.html', vehicle=vehicle)
    
    
    
    
@app.route('/view-vehicles')
def view_vehicles():
    return render_template('view_vehicles.html', vehicles=vehicle_list)




if __name__ == '__main__':
    app.run(debug=True)