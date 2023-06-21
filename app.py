from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
db = SQLAlchemy(app)

class User(db.Model):
    email = db.Column(db.String(120), primary_key=True)
    password = db.Column(db.String(80))
    apikey = db.Column(db.String(80))

    def __init__(self, email, password, apikey):
        self.email = email
        self.password = password
        self.apikey = apikey

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email, password=password).first()
        if user:
            # User exists, redirect to a protected route or display a success message
            return redirect(url_for('protected'))
        else:
            # Invalid credentials, display an error message
            return render_template('login.html', error='Invalid email or password')
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        apikey = request.form['apikey']
        user = User.query.filter_by(email=email).first()
        if user:
            # User already exists, display an error message
            return render_template('signup.html', error='User with this email already exists')
        new_user = User(email=email, password=password, apikey=apikey)
        db.session.add(new_user)
        db.session.commit()
        # User created, redirect to a protected route or display a success message
        return redirect(url_for('protected'))
    return render_template('signup.html')


@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/api')
def api():
    return render_template('api.html')

@app.route('/upload', methods=['POST'])
def upload():
    return render_template('index.html', )

if __name__ == '__main__':
    with app.app_context():
        app.run(debug=True)
