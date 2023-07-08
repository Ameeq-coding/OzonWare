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
