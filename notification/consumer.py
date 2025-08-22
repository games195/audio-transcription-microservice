import pika, sys, os, time
from send import mail

def main():
    # RabbitMQ
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(
            host="rabbitmq",
            port=5672
        )
    )
    channel = connection.channel()

    # Declare the text queue with durability for reliability
    channel.queue_declare(queue=os.getenv('TEXT_QUEUE', 'text'), durable=True)

    def callback(ch, method, properties, body):
        print(f"Received message: {body}")
        err = mail.notification(body)
        if err:
            print(f"Error processing message: {err}")
            ch.basic_nack(delivery_tag=method.delivery_tag)
        else:
            print("Message processed successfully")
            ch.basic_ack(delivery_tag=method.delivery_tag)

    # Set up message consumer
    channel.basic_consume(
        queue=os.getenv('TEXT_QUEUE'),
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
