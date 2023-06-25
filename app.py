from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
import os
from module.pdfTofeatures import feature_extraction       #for feature geting
import pickle
import hashlib
import random
import string
from flask import jsonify

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'  # SQL database
app.config['SECRET_KEY'] = 'your_secret_key'  # Set a secret key for session management
db = SQLAlchemy(app)
# Set the upload folder
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# Load the saved model
with open('models/rf_classifierPDF.pkl', 'rb') as file:
    model_pdf = pickle.load(file)


# Define the database model
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)
    api_key = db.Column(db.String(32), unique=True, nullable=True)

    def __repr__(self):
        return f"<User {self.username}>"

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session['username'] = user.username  # Store the user's email in the session
            return redirect('/logged-in')
        else:
            return "Invalid username or password"
        
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            return "Username already exists"
        
        new_user = User(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()
        
        return redirect('/login')
    
    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.pop('username', None)  # Remove the username from the session
    return redirect('/')

@app.route('/logged-in')
def logged_in():
    if 'username' in session:
        return redirect('/')
    else:
        return redirect('/login')

@app.route('/about')
def about():
    return render_template('about.html')

def generate_api_key(email):
    # Combine Gmail ID with a random string and hash it to generate a unique API key
    key = email + ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
    return hashlib.sha256(key.encode()).hexdigest()

@app.route('/api')
def api():
    if 'username' in session:
        username = session['username']
        user = User.query.filter_by(username=username).first()
        if user:
            api_key = user.api_key
            if not api_key:
                # Generate a new API key for the user if it doesn't exist
                api_key = generate_api_key(user.username)
                user.api_key = api_key
                db.session.commit()
            return render_template('api.html', username=username, api_key=api_key)
        else:
            return redirect('/login')
    else:
        return redirect('/login')
    
def check_api_key(api_key):
    user = User.query.filter_by(api_key=api_key).first()
    result=True
    try:
        if not user.api_key:
            result= False
        elif api_key!= user.api_key:
            result= False
    except:
        result= False

    return result
        
@app.route('/api/scan', methods=['POST'])
def api_scan():
    if request.method == 'POST':
        api_key = request.headers.get('X-API-Key')
        if not api_key:
            response_data = {
                "result": "error",
                "details": "Missing API key. Please include the API key in the request header."
            }
            return jsonify(response_data), 401

        # Check if the API key exists in the database
        if not check_api_key(api_key):
            response_data = {
                "result": "error",
                "details": "Incorrect API key. Please login to our website to get your API key."
            }
            return jsonify(response_data), 401

        file = request.files.get('document')
        if not file:
            response_data = {
                "result": "No file selected.",
                "details": "check your payload details and path of the file"
            }
            return jsonify(response_data), 400

        # Save the file to the upload folder
        filename = file.filename
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)

        result = prediction(file_path)
        os.remove(file_path)

        # Prepare the response data
        scan_result = "clean" if result == '[0]' else "malware"
        scan_details = "No malware found." if result == '[0]' else "Malware detected."

        response_data = {
            "result": scan_result,
            "details": scan_details
        }

        return jsonify(response_data), 200
    else:
        response_data = {
            "result": "error",
            "details": "Invalid request method."
        }
        return jsonify(response_data), 405





def prediction(file):  # features extraction
    return str(model_pdf.predict(feature_extraction(file)))

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if request.method == 'POST':
        file = request.files['file']
        if file.filename == '':
            return "No file selected"
        # Save the file to the upload folder
        filename = file.filename
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        result = prediction(file_path)
        os.remove(file_path)

        # Prepare the response data
        scan_result = "Your document has malware!" if result == '[1]' else "Your document is clean."
        scan_details = "No malware found" if result == '[0]' else "Malware detected."

        # Render the response.html template with the data
        return render_template('response.html', scan_result=scan_result, scan_details=scan_details)

    return "File upload failed."


    

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
