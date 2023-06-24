from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
import os
from module.pdfTofeatures import feature_extraction       #for feature geting
import pickle

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'  # SQL database
app.config['SECRET_KEY'] = 'your_secret_key'  # Set a secret key for session management
db = SQLAlchemy(app)
# Set the upload folder
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# Load the saved model
with open('rf_classifierPDF.pkl', 'rb') as file:
    model_pdf = pickle.load(file)


class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)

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

@app.route('/api')
def api():
    if 'username' in session:
        return render_template('api.html', username=session['username'])
    else:
        return redirect('/login')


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
