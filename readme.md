# Overview
This project demonstrates creating the following:
- Running RabbitMQ in a container
- Running a RabbitMQ subscriber application written in Python in a container.
- Running a RabbitMQ publisher application.
- Writing a Docker compose file to run the RabbitMQ container & the RabbitMQ subscriber container.
- Running the RabbitMQ container as a Kubernetes service.
- Running the RabbitMQ subscriber as a deployment.
- Auto-scaling the RabbitMQ subscriber deployment based on number of items in the queue.
- Deploying the RabbitMQ service, the RabbitMQ subscriber & the auto-scaler using Helm.

# The RabbitMQ publisher
This program is responsible for enqueueing items into the specified RabbitMQ queue.
It is written in Python & uses the Pika library to communicate with RabbitMQ.
This program is not containerized. This program is used to test the overall system.

# The RabbitMQ container
The rabbitmq:3-management docker image is used to run RabbitMQ in a container. It is 
used in the Compose/docker-compose.yml file. It exposes ports:
- 5672 (AMQP) 
- 15672 (Web management console)

# The RabbitMQ subscriber
This program is responsible for dequeueing items from the specified RabbitMQ queue.
It is written in Python & uses the Pika library to communicate with RabbitMQ.
This program is containerized. It does nothing with the messages, just dequeues 
the messages. 

Build the docker image using the following commands:
```
$ docker build . -t rmqsubscriber
```

We need to tag it so that we can upload the image to DockerHub container repository.
```
$ docker tag rmqsubscriber siddharthbarman/rmqsubscriber:1.0
```
In case of an incorrect tag, you can use the following command to remove the tag:
```
$ docker rmi siddharthbarmam/rmqsubscriber:1.0
```

Uploading the image to DockerHub.
```
$ docker login -u siddharthbarman
$ docker push siddharthbarman/rmqsubscriber:1.0
```

The container image is now available at siddharthbarman/rmqsubscriber:1.0 in Docker Hub.

# Creating helm chart for the application
## Planning the deployment
- RabbitMQ will be deployed as a deployment with number of replicas set to 1.
- A service will be created to provide stable IP and hostname and will route traffic from ports 5672 & 15672 to the RabbitMQ pod.
- The Subscriber python application will be pulled from the publicly available container image siddharthbarman/rmqsubscriber:1.0. 

## Creating the charts
- First create an empty helm project using ```helm create SampleApp```.
- Delete all files in the SampleApp/templates
- Create our yaml files for defining the RabbitMQ deployment, service and the Subscriber deployment.

# Deploying the application
The application will be deployments in its own namespace named 'samplens'. 

1. Create a Kubernetes namespace where the application will be deployed using ```kubectl create ns samplens```
2. Ensure you are in the SampleApp directory which contains the     Chart.yaml and other files using ```cd SampleApp```
3. Deploy the application using ```helm -n samplens install sampleapp .```. 
4. View all objects created in the namespace ``` kubectl get all -n samplens```
5. To apply changes use ```helm upgrade sampleapp -n samplens .```

# Testing the application
## Connecting to RabbitMQ from web browser
Since RabbitMQ is running with the Kubernetes cluster, to access it from a Windows Browser (e.g. Chrome) we need to forward the HTTP port 15672 from Rancher Desktop. This is done by clicking the "Port Forwarding" tab and clicking the "Forward" button for the rabbitmq-service entries as show below:

![Port forwarding from Rancher Desktop](port-forwarding.png "Port forwarding")

We should now be able to access the RabbitMQ web management interface by entering http://localhost:15672. Remember the username and password configured is 'mquser' and 'password123'. 

## Running the Publisher application
This python program is nun within the Kubernetes infrastructure. This is run directly on Windows. To run follow the steps below:
- Ensure you have Python3.8 or above installed
- Open a console prompt and cd into the Publisher directory and run the commands specified in the next few steps.
- Run ```python -m venv venv``` 
- Run ```venv\Scripts\activate```
- Run ```pip install -r requirements.txt```
- Run ```python publisher.py -h localhost -r 5672 -q test -u mquser -p password123``` 
- You can now enter any text and press ENTER to send the text to RabbitMQ.
- The RabbitMQ message will be read by the Subscriber application running within Kubernetes. You can see what it read by checking the logs using ```kubectl logs subscriber-deployment-db97945c4-tgwmn -n samplens```. Note, the pod name mentioned here will definitely not be the same, to see the pod names use the command ```kubectl get pods -n samplens``` 



