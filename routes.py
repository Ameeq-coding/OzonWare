from flask import render_template, request, redirect, session, jsonify
import os
import hashlib
import random
import string
from app import app, db
from database.database import User
from MLmodels.MLmodelLoading import scanpdf

@app.route('/')
def home():
    """
    Render the home page.
    """
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    Handle the login functionality.
    """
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
    """
    Handle the signup functionality.
    """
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
    """
    Handle the logout functionality.
    """
    session.pop('username', None)  # Remove the username from the session
    return redirect('/')

@app.route('/logged-in')
def logged_in():
    """
    Redirect to the home page if the user is logged in, otherwise redirect to the login page.
    """
    if 'username' in session:
        return redirect('/')
    else:
        return redirect('/login')

@app.route('/about')
def about():
    """
    Render the about page.
    """
    return render_template('about.html')

def generate_api_key(email):
    """
    Generate a unique API key based on the user's email.
    """
    # Combine Gmail ID with a random string and hash it to generate a unique API key
    key = email + ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
    return hashlib.sha256(key.encode()).hexdigest()

@app.route('/api')
def api():
    """
    Render the API page with the user's API key.
    """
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
    """
    Check if the provided API key is valid.
    """
    user = User.query.filter_by(api_key=api_key).first()
    result = True
    try:
        if not user.api_key:
            result = False
        elif api_key != user.api_key:
            result = False
    except:
        result = False

    return result
        
@app.route('/api/scan', methods=['POST'])
def api_scan():
    """
    Handle the API scan request.
    """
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
                "details": "Check your payload details and path of the file."
            }
            return jsonify(response_data), 400

        # Save the file to the upload folder
        filename = file.filename
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)

        result = scanpdf(file_path)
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

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    """
    Handle the file upload functionality.
    """
    if request.method == 'POST':
        file = request.files['file']
        if file.filename == '':
            return "No file selected"
        # Save the file to the upload folder
        filename = file.filename
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        result = scanpdf(file_path)
        os.remove(file_path)

        # Prepare the response data
        scan_result = "Your document has malware!" if result == '[1]' else "Your document is clean."
        scan_details = "No malware found" if result == '[0]' else "Malware detected."

        # Render the response.html template with the data
        return render_template('response.html', scan_result=scan_result, scan_details=scan_details)

    return "File upload failed."
