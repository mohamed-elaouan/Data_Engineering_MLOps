when try to download the dependencies(by requirements methods ) it throught me en exception for python version 
so i find this solution : 

`pip install "numpy>=1.26.4,<2.0" --only-binary=:all:
pip install pandas setuptools psycopg2-binary scikit-learn imbalanced-learn redis flask alibi-detect prometheus_client --only-binary=:all:`

requirement deleted => psycopg2
scikit-learn
imbalanced-learn
redis
flask
alibi-detect
prometheus_client

# Working with astro 

<!--  -->
# durring just building the astro airflow images 
`apache-airflow-providers-google
apache-airflow-providers-postgres`
<!--  -->
firstfull installation :
+ `curl -sSL install.astronomer.io | sudo bash -s` , then we can check it version => `astro version`
+ initialisation the astro with `astro dev init`
+ configurate the deployment in `.astro/config.yaml` file (for making an relation with include file that containe the api-key of our GCP account)
+ then run `astro dev start` that command create Dockerfile , stop it and add to Dockerfile this : `RUN pip install apache-airflow-providers-google`
+ i faced an issue on the astro builing their image and I changed the version of the astro [the firstest row] => the solution recommend (https://claude.ai/share/eb331463-7855-4e9c-947e-252693a44a0d)
> [TODO , gap between the  the current version and the tutorial advancement]
+ after that it make the connection 
+ build an pipeline in dags file
+ follow the steps in the Course Notes 

> feature storages steps 
+ install it on the python envirement as library dependencies 
+ download the image `docker pull redis`
+ run it as container `docker run -d --name redis-container -p 6379:6379 redis`

> Once we move to the stage of building the web application interface, this becomes an essential component for using and testing the machine learning model in real conditions.

At this level, we integrate different strategies to ensure that the ML model maintains good performance over time in production.

One of the most effective approaches is the implementation of data drift detection mechanisms, such as Alibi Detect. This type of tool helps identify when incoming data in production starts to differ from the training data distribution.

In other words, if new data patterns appear after the model has been deployed, the system can detect this shift. Without monitoring, these changes may gradually reduce the model’s performance and reliability over time.

However, for more advanced and production-ready systems, there are more powerful solutions than Alibi Detect. These include full model monitoring and observability platforms that provide not only drift detection but also:

performance tracking
real-time monitoring
root cause analysis
alerting systems
and automated retraining pipelines

These tools offer a more complete and robust approach to maintaining ML system performance in real-world environments.

| Tool         | Strength                       | Better than Alibi Detect? |
| ------------ | ------------------------------ | ------------------------- |
| Evidently AI | Full monitoring dashboards     | ✅ Yes                     |
| NannyML      | No-label performance tracking  | ✅ Yes (unique feature)    |
| Deepchecks   | Pipeline validation            | ✅ Yes                     |
| Arize AI     | Enterprise + LLM observability | ✅ Much stronger           |
| WhyLabs      | Scalable + privacy             | ✅ Yes                     |
| Alibi Detect | Lightweight detection library  | ❌ Baseline tool           |


> in the promotheus the think `host.docker.internal:5000` witch mean the application will be running onto the docker internal server  with the 5000 port 
