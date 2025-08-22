import os, gridfs, pika, json
from flask import Flask, request, send_file
from flask_pymongo import PyMongo
from auth import validate
from auth_service import access
from storage import util
from bson.objectid import ObjectId

server = Flask(__name__)

# MongoDB connections for audio and text storage
# Separate databases for audio files and transcription results
mongo_audio = PyMongo(
    server,
    uri=f"mongodb://{os.getenv('MONGO_USER')}:{os.getenv('MONGO_PASSWORD')}@{os.getenv('MONGO_HOST')}/audios?authSource=admin"
)
mongo_text = PyMongo(
    server,
    uri=f"mongodb://{os.getenv('MONGO_USER')}:{os.getenv('MONGO_PASSWORD')}@{os.getenv('MONGO_HOST')}/texts?authSource=admin"
)

# GridFS instances for handling large file storage
fs_audios = gridfs.GridFS(mongo_audio.db)
fs_texts = gridfs.GridFS(mongo_text.db)

# RabbitMQ connection for message queuing
connection = pika.BlockingConnection(pika.ConnectionParameters("rabbitmq"))
channel = connection.channel()

# Declare the audio queue with durability for reliability
channel.queue_declare(queue='audio', durable=True)

@server.route('/login', methods=['POST'])
def login():
    token, err = access.login(request)

    if not err:
        return token
    else:
        return err

@server.route('/upload', methods=['POST'])
def upload():
    access, err = validate.token(request)

    if err:
        return err

    access = json.loads(access)

    # Check if user has admin privileges
    if access['is_admin']:
        # Validate exactly one file is uploaded
        if len(request.files) > 1 or len(request.files) < 1:
            return 'Upload exactly 1 file required', 400

        # Process each uploaded file (should be exactly one)
        for _, f in request.files.items():
            err = util.upload_file(f, fs_audios, channel, access)

            if err:
                return err

        return 'File uploaded successfully', 200

    return 'Unauthorized', 401

@server.route('/download', methods=['GET'])
def download():
    access, err = validate.token(request)

    if err:
        return err

    access = json.loads(access)

    # Check if user has admin privileges
    if access['is_admin']:
        file_id_string = request.args.get('file_id')

        if not file_id_string:
            return "file_id is required", 400

        try:
            # Retrieve transcription file from GridFS
            out = fs_texts.get(ObjectId(file_id_string))
            return send_file(out, download_name=f"{file_id_string}.txt")
        except Exception as e:
            print(e)
            return "Internal server error", 500

    return 'Unauthorized', 401

if __name__ == '__main__':
    server.run(host='0.0.0.0', port=8080)