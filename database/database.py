from app import db

# Define the database model
class User(db.Model):
    __tablename__ = 'users'  # Specify the table name in the database
    id = db.Column(db.Integer, primary_key=True)  # Define the 'id' column as the primary key
    username = db.Column(db.String(50), unique=True, nullable=False)  # Define the 'username' column as a unique string with a maximum length of 50 characters
    password = db.Column(db.String(50), nullable=False)  # Define the 'password' column as a string with a maximum length of 50 characters
    api_key = db.Column(db.String(32), unique=True, nullable=True)  # Define the 'api_key' column as a unique string with a maximum length of 32 characters (nullable)
    
    def __repr__(self):
        """
        Returns a string representation of the User object.
        """
        return f"<User {self.username}>"
