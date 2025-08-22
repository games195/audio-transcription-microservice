import jwt, datetime, os
from flask import Flask, request
from flask_mysqldb import MySQL

server = Flask(__name__)
mysql = MySQL(server)

# MySQL database configuration from environment variables
server.config['MYSQL_HOST'] = os.getenv('MYSQL_HOST')
server.config['MYSQL_USER'] = os.getenv('MYSQL_USER')
server.config['MYSQL_PASSWORD'] = os.getenv('MYSQL_PASSWORD')
server.config['MYSQL_DB'] = os.getenv('MYSQL_DB')

@server.route('/login', methods=['POST'])
def login():
    auth = request.authorization
    if not auth or not auth.username or not auth.password:
        return {'message': 'Could not verify'}, 401

    # Query database for user credentials
    cur = mysql.connection.cursor()
    res = cur.execute(
        "SELECT email, password from users WHERE email = %s", (auth.username,)
    )

    # Check if user exists in database
    if res > 0:
        user_row = cur.fetchone()
        email = user_row[0]
        password = user_row[1]

        # Validate credentials (Note: In production, passwords should be hashed)
        if auth.username != email or auth.password != password:
            return {'message': 'Invalid credentials'}, 401

        # Generate JWT token for authenticated user
        return create_jwt(auth.username, os.environ.get('JWT_SECRET'), True)

    return {'message': 'Invalid credentials'}, 401

@server.route('/validate', methods=['POST'])
def validate():
    token = request.headers.get('Authorization')
    if not token:
        return {'message': 'Token is missing'}, 401

    # Remove 'Bearer ' prefix from token
    token = token.split(" ")[1]

    try:
        # Decode and validate JWT token
        decoded = jwt.decode(token, os.environ.get('JWT_SECRET'), algorithms=['HS256'])
        return decoded, 200
    except jwt.ExpiredSignatureError:
        return {'message': 'Token has expired'}, 401
    except jwt.InvalidTokenError:
        return {'message': 'Invalid token'}, 401

def create_jwt(email, secret, is_admin):
    return jwt.encode(
        {
            'email': email,
            'is_admin': is_admin,
            'exp': datetime.datetime.now(tz=datetime.timezone.utc) + datetime.timedelta(days=1),
            'iat': datetime.datetime.now(tz=datetime.timezone.utc)
        },
        secret,
        algorithm='HS256'
    )

if __name__ == '__main__':
    server.run(host='0.0.0.0', port=5000)