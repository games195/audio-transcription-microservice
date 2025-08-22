import pika, sys, os, time
from pymongo import MongoClient
import gridfs
from transcribe import transcribe_audio

def main():
    client = MongoClient(f"mongodb://{os.getenv('MONGO_USER')}:{os.getenv('MONGO_PASSWORD')}@{os.getenv('MONGO_HOST')}/audios?authSource=admin")
    db_audios = client["audios"]
    db_text = client["text_transcription"]

    # GridFS instances for handling large file storage
    fs_audios = gridfs.GridFS(db_audios)
    fs_texts = gridfs.GridFS(db_text)

    # Establish RabbitMQ connection
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(
            host="rabbitmq",
            port=5672
        )
    )
    channel = connection.channel()

    # Declare the audio queue
    channel.queue_declare(queue=os.getenv('AUDIO_QUEUE', 'audio'), durable=True)

    def callback(ch, method, properties, body):
        err = transcribe_audio.start(body, fs_audios, fs_texts, channel)
        if err:
            ch.basic_nack(delivery_tag=method.delivery_tag)
        else:
            ch.basic_ack(delivery_tag=method.delivery_tag)

    # Set up message consumer
    channel.basic_consume(
        queue=os.getenv('AUDIO_QUEUE'),
        on_message_callback=callback
    )

    print("Waiting for messages... To exit press CTRL+C")
    channel.start_consuming()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Exiting...")
        sys.exit(0)
