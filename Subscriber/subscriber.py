#!/usr/bin/env python
import pika
import sys
import time
import uuid
import os
from typing import List
from typing import Dict
from functools import partial

ERROR_INVALID_PARAMS = 1
ERROR_SUCCESS = 0
ARG_HOST = '-h'
ARG_PORT = '-r'
ARG_QUEUE = '-q'
ARG_USER = '-u'
ARG_PASSWORD = '-p'
ARG_DELAY_SEC = "-d"
ARG_ENV = "--from-env"
GLOBAL_DELAY_SEC = 0
GLOBAL_CONSUMER_TAG = ''

def args_to_dict(argv: List[str]) -> Dict[str, str]:
    result = {}
    last_key = ''
    for n, v in enumerate(argv):
        if n % 2 != 0:
            last_key = v
            result[v] = None
        else:
            if n > 0: result[last_key] = v
    return result


def help():
    print("Reads messages from a RabbitMQ queue.")
    print("Syntax:")
    print("-h <host> -r <port> -q <queue> -u <user> -p <password> -d <delay>")


def callback(ch, method, properties, body):
    print(f" [x] Received {body}")
    msg = body.decode('utf-8')
    if msg == 'q':
        ch.basic_ack(delivery_tag=method.delivery_tag)
        ch.basic_cancel(consumer_tag=GLOBAL_CONSUMER_TAG)
        print("Stopped.")
        sys.exit()
    else:
        time.sleep(GLOBAL_DELAY_SEC)
        ch.basic_ack(delivery_tag=method.delivery_tag)


def start(rabbitmq_host: str, rabbit_port: int, rabbit_user: str, rabbit_password: str, 
          rabbit_queue: str):
    global GLOBAL_CONSUMER_TAG
    print("Connecting to {0}:{1}".format(rabbitmq_host, rabbit_port))
    credentials = pika.PlainCredentials(rabbit_user, rabbit_password)
    parameters = pika.ConnectionParameters(host=rabbitmq_host, port=rabbit_port, credentials=credentials)
    connection = pika.BlockingConnection(parameters)

    channel = connection.channel()
    channel.basic_qos(prefetch_count=1)
    channel.queue_declare(queue=rabbit_queue, durable=True)
    print("Queue declared.")
    GLOBAL_CONSUMER_TAG = uuid.uuid1().hex
    channel.basic_consume(queue=rabbit_queue, auto_ack=False, on_message_callback=callback)    
    print("Waiting for messages...")
    channel.start_consuming()


def main(argv: List[str]) -> int:
    global GLOBAL_DELAY_SEC
    print(argv)

    rabbit_host = ""
    rabbit_port = 0
    rabbit_user = ""
    rabbit_password = ""
    rabbit_queue = ""
    process_delay = 0

    if len(argv) == 1:
        help()
        return ERROR_INVALID_PARAMS
    elif len(argv) == 2 and argv[1] == ARG_ENV:
        print("Using configuration from environment.")
        rabbit_host = os.environ['RMQ_HOST']
        rabbit_port = int(os.environ['RMQ_PORT'])
        rabbit_user = os.environ['RMQ_USER']
        rabbit_password = os.environ['RMQ_PASS']
        rabbit_queue = os.environ['RMQ_QUEUE']
        GLOBAL_DELAY_SEC = int(os.environ.get('PROCESS_DELAY', "0"))
    else:
        args = args_to_dict(sys.argv)
        rabbit_host = args[ARG_HOST]
        rabbit_port = int(args[ARG_PORT])
        rabbit_user = args[ARG_USER]
        rabbit_password = args[ARG_PASSWORD]
        rabbit_queue = args[ARG_QUEUE]
        if ARG_DELAY_SEC in args:            
            GLOBAL_DELAY_SEC = int(args[ARG_DELAY_SEC]) 
    
    start(rabbit_host, rabbit_port, rabbit_user, rabbit_password, rabbit_queue)
    return ERROR_SUCCESS

main(sys.argv)


