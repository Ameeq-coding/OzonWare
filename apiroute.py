from flask import render_template, request, redirect, session, jsonify
import os
import hashlib
import random
import string
from app import app, db
from database.database import User
from MLmodels.MLmodelLoading import scanpdf
from MLmodels.officeScanner import scanofficefile

office_EXTENSIONS = {'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx'}

@app.route('/api/applogin', methods=['POST'])
def api_login():
    """
    Handle the API login request.
    """
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # Check if the username and password are provided
        if not username or not password:
            response_data = {
                "result": "error",
                "details": "Invalid username or password."
            }
            return jsonify(response_data), 400

        # Retrieve the user from the database
        user = User.query.filter_by(username=username).first()

        # Check if the user exists and the password is correct
        if user and user.password==password:
            response_data = {
                "result": "success",
                "details": "Login successful.",
                "api_key": user.api_key
            }
            return jsonify(response_data), 200
        else:
            response_data = {
                "result": "error",
                "details": "Invalid username or password."
            }
            return jsonify(response_data), 401

    else:
        response_data = {
            "result": "error",
            "details": "Invalid request method."
        }
        return jsonify(response_data), 405
    

@app.route('/api/appsignup', methods=['POST'])
def api_signup():
    """
    Handle the API signup request.
    """
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # Check if the username and password are provided
        if not username or not password:
            response_data = {
                "result": "error",
                "details": "Invalid username or password."
            }
            return jsonify(response_data), 400

        # Check if the username is already taken
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            response_data = {
                "result": "error",
                "details": "Username already taken."
            }
            return jsonify(response_data), 409

        # Create a new user and save it to the database
        new_user = User(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()

        response_data = {
            "result": "success",
            "details": "User created successfully.",
            "api_key": new_user.api_key
        }
        return jsonify(response_data), 201

    else:
        response_data = {
            "result": "error",
            "details": "Invalid request method."
        }
        return jsonify(response_data), 405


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
    Check if the provided API key is valid and associated with a user.
    """
    user = User.query.filter_by(api_key=api_key).first()
    if user and user.api_key == api_key:
        return True
    return False

        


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

        # Check if the file has a office extension
        filename = file.filename
        file_extension = os.path.splitext(filename)[1].lower()
        if allowed_file(filename,office_EXTENSIONS):
            # Save the file to the upload folder
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], 'target'+file_extension)
            file.save(file_path)

            result = scanofficefile(file_path)
            os.remove(file_path)

            # Prepare the response data
            scan_result = "clean" if result == 0 else "malware"
            scan_details = "No malware found." if result == 0 else "Malware detected."

            response_data = {
                "result": scan_result,
                "details": scan_details
            }

            return jsonify(response_data), 200
        

        if not allowed_file(filename,{'pdf'}):
            response_data = {
                "result": "error",
                "details": "Invalid file format. Only PDF and office files are supported."
            }
            return jsonify(response_data), 400

        # Save the file to the upload folder
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], 'target.pdf')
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

def allowed_file(filename,ALLOWED_EXTENSIONS):
    """
    Check if the file has a valid extension.
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
