CREATE USER 'auth_user'@'%' IDENTIFIED BY 'auth_password';
CREATE USER 'auth_user'@'localhost' IDENTIFIED BY 'auth_password';
CREATE USER 'auth_user'@'%.local' IDENTIFIED BY 'auth_password';

CREATE DATABASE auth;

GRANT ALL PRIVILEGES ON auth.* TO 'auth_user'@'%';
GRANT ALL PRIVILEGES ON auth.* TO 'auth_user'@'localhost';
GRANT ALL PRIVILEGES ON auth.* TO 'auth_user'@'%.local';

USE auth;

CREATE TABLE users (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);

INSERT INTO users (email, password) VALUES ('ale@email.com', '123');

