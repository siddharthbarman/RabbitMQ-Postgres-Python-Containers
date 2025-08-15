#!/usr/bin/env python
import pika
import sys
from typing import List
from typing import Dict

ERROR_INVALID_PARAMS = 1
ERROR_SUCCESS = 0
ARG_HOST = '-h'
ARG_PORT = '-r'
ARG_QUEUE = '-q'
ARG_USER = '-u'
ARG_PASSWORD = '-p'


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
    print("Sends messages to a RabbitMQ queue.")
    print("Syntax:")
    print("-h <host> -r <port> -q <queue> -u <user> -p <password>")


def start(rabbitmq_host: str, rabbit_port: int, rabbit_user: str, rabbit_password: str, rabbit_queue: str):
    credentials = pika.PlainCredentials(rabbit_user, rabbit_password)
    parameters = pika.ConnectionParameters(host=rabbitmq_host, port=rabbit_port, credentials=credentials)
    connection = pika.BlockingConnection(parameters)
    channel = connection.channel()
    channel.queue_declare(queue=rabbit_queue, durable=True)

    print("Type the message to send and press ENTER.")
    print("Press ENTER without typing a message to quit.")
    stop_loop = False

    while stop_loop == False:
        msg = input()
        if len(msg) > 0:
            channel.basic_publish(exchange='', routing_key=rabbit_queue, body=msg)
            print(" Message sent.")
        else:
            stop_loop = True


def main(argv: List[str]) -> int:
    if len(argv) == 1:
        help()
        return ERROR_INVALID_PARAMS
    else:
        args = args_to_dict(sys.argv)
        start(args[ARG_HOST], args[ARG_PORT], args[ARG_USER], args[ARG_PASSWORD], args[ARG_QUEUE])
        return ERROR_SUCCESS

main(sys.argv)


