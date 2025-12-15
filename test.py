import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from sklearn.ensemble import RandomForestClassifier
import pickle

dataset = pd.read_csv("Dataset/water_potability.csv", usecols=['ph', 'Conductivity', 'Turbidity', 'Organic_carbon', 'Potability'])
dataset.fillna(dataset.mean(), inplace = True)
Y = dataset['Potability']
X = dataset.values
X = X[:,0:dataset.shape[1]-1]

print(X)
print(Y)
print(np.unique(Y))

scaler = StandardScaler()
X = scaler.fit_transform(X)

indices = np.arange(X.shape[0])
np.random.shuffle(indices)#shuffle dataset values
X = X[indices]
Y = Y[indices]

X_train, X_test, y_train, y_test = train_test_split(X, Y, test_size=0.1)
'''
rf_cls = RandomForestClassifier()
rf_cls.fit(X, Y)
predict = rf_cls.predict(X_test)
acc = accuracy_score(y_test, predict)
print(acc)
f = open('model/rf.pckl', 'wb')
pickle.dump(rf_cls, f)
f.close()
'''
f = open('model/rf.pckl', 'rb')
rf_cls = pickle.load(f)
f.close()
predict = rf_cls.predict(X_test)
acc = accuracy_score(y_test, predict)
print(acc)

def getPrediction(ph, conductivity, turbidity, carbon):
    global scaler, rf_cls
    data = []
    data.append([ph, conductivity, turbidity, carbon])
    data = np.asarray(data)
    data = scaler.transform(data)
    predict = rf_cls.predict(data)[0]
    status = "Prediction = Safe Water"
    if predict == 0:
        status = "Prediction = Unsafe Water"
    return status

predict = getPrediction(7, 15, 9, 12)
print(predict)

predict = getPrediction(172, 278, 4, 5)
print(predict)
