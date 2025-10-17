import json
import pandas as pd
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.preprocessing import MinMaxScaler, StandardScaler, LabelEncoder
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import GridSearchCV
import boto3
from io import StringIO

# This is the order for the JSON, and an example of the data:
# CreditScore,Geography,Gender,Age,Tenure,Balance,
# NumOfProducts,HasCrCard,IsActiveMember,EstimatedSalary,
# Exited,Complain,Satisfaction Score,Card Type,Point Earned
# 608,Spain,Female,41,1,83807.86,1,0,1,112542.58,0,1,3,DIAMOND,456

s3_client = boto3.client('s3', region_name='us-east-1')

bucket_name = 'aiml-phase2'  
customerDataFileKey = 'customer_data.json' 
csvDataFileKey = 'Customer-Churn-Records.csv' 

responseCSV = s3_client.get_object(Bucket=bucket_name, Key=csvDataFileKey)
csv_content = responseCSV['Body'].read().decode('utf-8')
csv_buffer = StringIO(csv_content)

responseParsed = s3_client.get_object(Bucket=bucket_name, Key=customerDataFileKey)
json_content = responseParsed['Body'].read().decode('utf-8')
data = json.loads(json_content)
churnPrediction_df = pd.DataFrame([data])

churnPrediction_df = churnPrediction_df.drop(["Exited"], axis=1)

bank_df = pd.read_csv(csv_buffer)

bank_df = bank_df.drop(["RowNumber", "CustomerId", "Surname"], axis=1)

print("Dataframes done")

missing_values = bank_df.isnull().sum()
columns_with_missing_values = missing_values[missing_values > 0]
print(columns_with_missing_values)


# Calcualte the mean of the numerical data
credit_score_mean = bank_df['CreditScore'].mean()
age_mean = bank_df['Age'].mean()
points_earned_mean = bank_df['Point Earned'].mean()

#fill ins missing values with the calculated means
bank_df['CreditScore'] = bank_df['CreditScore'].fillna(credit_score_mean)
bank_df['Age'] = bank_df['Age'].fillna(age_mean)
bank_df['Point Earned'] = bank_df['Point Earned'].fillna(points_earned_mean)

#Impute Card type, Gender and Card Type using mode
gender_mode = bank_df['Gender'].mode()[0]
card_type_mode = bank_df['Card Type'].mode()[0]
geography_mode = bank_df['Geography'].mode()[0]

bank_df['Gender'] = bank_df['Gender'].fillna(gender_mode)
bank_df['Card Type'] = bank_df['Card Type'].fillna(card_type_mode)
bank_df['Geography'] = bank_df['Geography'].fillna(geography_mode)

print("Missing values imputed")

#use label encoder to encode the categorical data
encoder = LabelEncoder()
for col in bank_df.columns:
    if(col == "Gender" or col == "Card Type" or col == 'Geography'):
        bank_df[col] = encoder.fit_transform(bank_df[col])

        churnPrediction_df[col] = encoder.fit_transform(churnPrediction_df[col])
        

x_train, x_test, y_train, y_test = train_test_split(bank_df.drop("Exited", axis=1), bank_df["Exited"], test_size=0.2, random_state=42)


min_max_scaler = MinMaxScaler()
min_max_df = min_max_scaler.fit_transform(x_train)
min_max_df = pd.DataFrame(min_max_df)


grid_for_knn = {"n_neighbors": [3, 5, 9]}
model_knn_min_max = GridSearchCV(KNeighborsClassifier(), grid_for_knn, refit=True, verbose=3)
model_knn_min_max.fit(min_max_df, y_train)
print(model_knn_min_max.best_params_)
print(model_knn_min_max.best_estimator_)
print(model_knn_min_max.best_score_)

min_max_test_df = min_max_scaler.fit_transform(x_test)

knn = model_knn_min_max.best_estimator_
knn.fit(min_max_df, y_train)

churnPrediction_scaled = min_max_scaler.fit_transform(churnPrediction_df)
churnPrediction = knn.predict(churnPrediction_scaled)

sns_client = boto3.client('sns', region_name='us-east-1')

# Define the topic ARN and the message
topic_arn = 'arn:aws:sns:us-east-1:966577136513:AIML-Phase2'
subject = 'Churn Prediction'
message = "Bad Response"
if churnPrediction[0] == 1:
    message = "Customer is likely to leave"
else:
    message = "Customer is likely to stay"


# Publish the message to the SNS topic
email = sns_client.publish(
    TopicArn=topic_arn,
    Message=message
)