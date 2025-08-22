import pika, json, tempfile, os
from bson.objectid import ObjectId
import whisper

# Load Whisper model
MODEL = whisper.load_model("tiny")

def whisper_transcribe(audio_file):
    result = MODEL.transcribe(audio_file)
    return result['text']

def start(message, fs_audios, fs_texts, channel):
    message = json.loads(message)

    # Create temporary file for audio processing
    tf = tempfile.NamedTemporaryFile()
    
    # Retrieve audio file from GridFS storage
    out = fs_audios.get(ObjectId(message['audio_file_id']))
    
    # Write audio data to temporary file
    tf.write(out.read())
    
    # Transcribe audio using Whisper model
    transcription = whisper_transcribe(tf.name)
    tf.close()

    print(transcription)

    # Write transcription to temporary text file
    tf_path = tempfile.gettempdir() + f"/{message['audio_file_id']}.txt"
    with open(tf_path, 'wb') as f:
        f.write(transcription.encode())

    # Store transcription file in GridFS
    with open(tf_path, 'rb') as tf_read:
        file_id = fs_texts.put(tf_read, content_type='text/plain')
    os.remove(tf_path)  # Clean up temporary transcription file

    # Update message with transcription file ID
    message['text_file_id'] = str(file_id)

    try:
        # Publish notification message to trigger email notification
        channel.basic_publish(
            exchange='',
            routing_key=os.getenv('TEXT_QUEUE'),
            body=json.dumps(message),
            properties=pika.BasicProperties(
                delivery_mode=pika.spec.PERSISTENT_DELIVERY_MODE
            )
        )
    except Exception as e:
        # Clean up stored file if notification publishing fails
        fs_texts.delete(file_id)
        return f"Error publishing message: {str(e)}"
