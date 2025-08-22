import pika, json

def upload_file(file, fs, channel, access):
    try:
        # Upload file to GridFS storage
        file_id = fs.put(file, filename=file.filename)
    except Exception as e:
        return f"Error uploading file: {str(e)}", 500

    # Create message payload for transcription queue
    message = {
        'audio_file_id': str(file_id),
        'text_file_id': None,  # Will be populated after transcription
        'email': access['email'],  # User email for notification
    }

    try:
        # Publish message to audio processing queue
        channel.basic_publish(
            exchange='',
            routing_key='audio',
            body=json.dumps(message),
            properties=pika.BasicProperties(
                delivery_mode=pika.spec.PERSISTENT_DELIVERY_MODE
            )
        )
    except Exception as e:
        # Clean up uploaded file if queue publishing fails
        fs.delete(file_id)
        return "Internal Server Error", 500

