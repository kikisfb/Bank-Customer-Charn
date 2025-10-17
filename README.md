# PROG74000_Project

### Run MLFlow Server
mlflow server --host 127.0.0.1 --port 8080

### Access HTTP API for our Model
In order to use our model, you need to send an HTTP GET request to this URL:
https://m266uhh4r22o3ztkq33omrs4640gotlf.lambda-url.us-east-1.on.aws/
and ensure that you are setting the following header correctly.
"Content-Type: application/json"

And use the following as a guideline for the body of the message


{
  "CreditScore": 608,
  "Geography": "Spain",
  "Gender": "Female",
  "Age": 41,
  "Tenure": 1,
  "Balance": 83807.86,
  "NumOfProducts": 1,
  "HasCrCard": 0,
  "IsActiveMember": 1,
  "EstimatedSalary": 112542.58,
  "Exited": 0,
  "Complain": 1,
  "Satisfaction Score": 3,
  "Card Type": "DIAMOND",
  "Point Earned": 456
}

In order to get a response over email, you need to be signed up to it on AWS.
