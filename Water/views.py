from django.shortcuts import render
from django.template import RequestContext
from django.contrib import messages
from django.http import HttpResponse
import numpy as np
import os
import json
from web3 import Web3, HTTPProvider
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from sklearn.ensemble import RandomForestClassifier
import pickle

global username, billList, resourceList

#function to call contract
def getContract():
    global contract, web3
    blockchain_address = 'http://127.0.0.1:9545'
    web3 = Web3(HTTPProvider(blockchain_address))
    web3.eth.defaultAccount = web3.eth.accounts[0]
    compiled_contract_path = 'WaterResources.json' #WaterResources contract file
    deployed_contract_address = '0xd374Cb05bd6187D6cF905D7bBD85f2b704fBDD29' #contract address
    with open(compiled_contract_path) as file:
        contract_json = json.load(file)  # load contract info as JSON
        contract_abi = contract_json['abi']  # fetch contract's abi - necessary to call its functions
    file.close()
    contract = web3.eth.contract(address=deployed_contract_address, abi=contract_abi)
getContract()

def getResourceList():
    global resourceList, contract
    resourceList = []
    count = contract.functions.getResourceCount().call()
    for i in range(0, count):
        rid = contract.functions.getResourceid(i).call()
        area = contract.functions.getAreaname(i).call()
        allocation = contract.functions.getAllocatedwater(i).call()
        types = contract.functions.getAllocationtype(i).call()
        allocate_date = contract.functions.getAllocateddate(i).call()
        quality = contract.functions.getWaterquality(i).call()
        resourceList.append([rid, area, allocation, types, allocate_date, quality])

def getBillList():
    global billList, contract
    billList = []
    count = contract.functions.getBillCount()().call()
    for i in range(0, count):
        bill = contract.functions.getBillno(i).call()
        cid = contract.functions.getCustomerid(i).call()
        cname = contract.functions.getCustomername(i).call()
        consume = contract.functions.getConsumewater(i).call()
        amount = contract.functions.getBillamount(i).call()
        bill_date = contract.functions.getBilldate(i).call()
        payment = contract.functions.getPayment(i).call()
        billList.append([bill, cid, cname, consume, amount, bill_date, payment])

getResourceList()
getBillList()

dataset = pd.read_csv("Dataset/water_potability.csv", usecols=['ph', 'Conductivity', 'Turbidity', 'Organic_carbon', 'Potability'])
dataset.fillna(dataset.mean(), inplace = True)
Y = dataset['Potability']
X = dataset.values
X = X[:,0:dataset.shape[1]-1]

scaler = StandardScaler()
X = scaler.fit_transform(X)

indices = np.arange(X.shape[0])
np.random.shuffle(indices)#shuffle dataset values
X = X[indices]
Y = Y[indices]

X_train, X_test, y_train, y_test = train_test_split(X, Y, test_size=0.1)

rf_cls = RandomForestClassifier()
rf_cls.fit(X, Y)
f = open('model/rf.pckl', 'rb')
rf_cls = pickle.load(f)
f.close() 

def ViewBillAction(request):
    if request.method == 'POST':
        global billList
        bill_no = request.POST.get('t1', False)
        output = '<table border=1 align=center width=100%><tr><th><font size="3" color="black">Bill No</th><th><font size="3" color="black">Customer ID</th>'
        output+='<th><font size="3" color="black">Customer Name</th><th><font size="3" color="black">Consumed Water</th>'
        output+='<th><font size="3" color="black">Bill Amount</th><th><font size="3" color="black">Bill Date</th><th><font size="3" color="black">Payment Status</th></tr>'
        for i in range(len(billList)):
            bl = billList[i]
            if bl[0] == bill_no:
                output += '<tr><td><font size="3" color="black">'+str(bl[0])+'</td><td><font size="3" color="black">'+str(bl[1])+'</td>'
                output += '<td><font size="3" color="black">'+str(bl[2])+'</td><td><font size="3" color="black">'+str(bl[3])+'</td>'
                output += '<td><font size="3" color="black">'+str(bl[4])+'</td><td><font size="3" color="black">'+str(bl[5])+'</td><td><font size="3" color="black">'+str(bl[6])+'</td></tr>'
        output += "</table><br/><br/><br/><br/>"    
        context= {'data':output}
        return render(request, 'index.html', context)

def ViewBill(request):
    if request.method == 'GET':
        return render(request, 'ViewBill.html', {})

def PaymentAction(request):
    if request.method == 'GET':
        global billList
        bill_no = request.GET.get('requester', False)
        for i in range(len(billList)):
            bl = billList[i]
            if bl[0] == bill_no:
                bl[6] = "Payment Done"
                contract.functions.updatePayment(i, "Payment Done").transact()
                break
        context= {'data':"Payment Successfully Completed"}
        return render(request, 'AdminScreen.html', context)    
        

def AcceptPayment(request):
    if request.method == 'GET':
        global billList
        output = '<table border=1 align=center width=100%><tr><th><font size="3" color="black">Bill No</th><th><font size="3" color="black">Customer ID</th>'
        output+='<th><font size="3" color="black">Customer Name</th><th><font size="3" color="black">Consumed Water</th>'
        output+='<th><font size="3" color="black">Bill Amount</th><th><font size="3" color="black">Bill Date</th>'
        output+='<th><font size="3" color="black">Accept Payment</th></tr>'
        for i in range(len(billList)):
            bl = billList[i]
            if bl[6] == 'Pending':
                output += '<tr><td><font size="3" color="black">'+str(bl[0])+'</td><td><font size="3" color="black">'+str(bl[1])+'</td>'
                output += '<td><font size="3" color="black">'+str(bl[2])+'</td><td><font size="3" color="black">'+str(bl[3])+'</td>'
                output += '<td><font size="3" color="black">'+str(bl[4])+'</td><td><font size="3" color="black">'+str(bl[5])+'</td>'
                output +='<td><a href=\'PaymentAction?requester='+bl[0]+'\'><font size=3 color=red>Click Here to Accept Payment</font></a></td></tr>'
        output += "</table><br/><br/><br/><br/>"    
        context= {'data':output}
        return render(request, 'AdminScreen.html', context)        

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

def GenerateBill(request):
    if request.method == 'GET':
        return render(request, 'GenerateBill.html', {})

def GenerateBillAction(request):
    if request.method == 'POST':
        global username, billList
        cid = request.POST.get('t1', False)
        cname = request.POST.get('t2', False)
        consume = request.POST.get('t3', False)
        bill_amt = request.POST.get('t4', False)
        bill_date = request.POST.get('t5', False)
        bill_no = str(len(billList) + 1)

        msg = contract.functions.saveBill(bill_no, cid, cname, consume, bill_amt, bill_date, "Pending").transact()
        tx_receipt = web3.eth.waitForTransactionReceipt(msg)
        billList.append([bill_no, cid, cname, consume, bill_amt, bill_date, "Pending"])
        status = '<font size="3" color="blue">Bill details saved in Blockchain with below transaction details</font><br/><br/>'
        status += str(tx_receipt)
        context= {'data':status}
        return render(request, 'AdminScreen.html', context)        

def AllocateWaterAction(request):
    if request.method == 'POST':
        global username, resourceList
        area_name = request.POST.get('t1', False)
        allocated_water = request.POST.get('t2', False)
        allocation_type = request.POST.get('t3', False)
        allocated_date = request.POST.get('t4', False)
        ph = request.POST.get('t5', False)
        conductivity = request.POST.get('t6', False)
        turbidity = request.POST.get('t7', False)
        carbon = request.POST.get('t8', False)
        prediction = getPrediction(float(ph.strip()), float(conductivity.strip()), float(turbidity.strip()), float(carbon.strip()))
        resource_id = str(len(resourceList) + 1)
        quality = ph+","+conductivity+","+turbidity+","+carbon+","+prediction
        msg = contract.functions.saveResource(resource_id, area_name, allocated_water, allocation_type, allocated_date, quality).transact()
        tx_receipt = web3.eth.waitForTransactionReceipt(msg)
        resourceList.append([resource_id, area_name, allocated_water, allocation_type, allocated_date, quality])
        status = '<font size="3" color="blue">Water Quality '+prediction+"<br/>Resources details saved in Blockchain with below transaction details<br/><br/></font>"
        status += str(tx_receipt)
        context= {'data':status}
        return render(request, 'AdminScreen.html', context)

def AllocateWater(request):
    if request.method == 'GET':
        return render(request, 'AllocateWater.html', {})

def AdminLogin(request):
    if request.method == 'GET':
        return render(request, 'AdminLogin.html', {})

def index(request):
    if request.method == 'GET':
        return render(request, 'index.html', {})

def AccessAllocation(request):
    if request.method == 'GET':
        global resourceList
        output = '<table border=1 align=center width=100%><tr><th><font size="3" color="black">Resource ID</th><th><font size="3" color="black">Area Name</th>'
        output+='<th><font size="3" color="black">Allocated Water</th><th><font size="3" color="black">Allocation Type</th>'
        output+='<th><font size="3" color="black">Allocated Date</th><th><font size="3" color="black">Water PH Value</th>'
        output+='<th><font size="3" color="black">Conductivity</th><th><font size="3" color="black">Turbidity</th>'
        output+='<th><font size="3" color="black">Organic Carbon</th><th><font size="3" color="black">Water Quality Prediction</th></tr>'
        for i in range(len(resourceList)):
            rl = resourceList[i]
            quality = rl[5].split(",")
            output += '<tr><td><font size="3" color="black">'+str(rl[0])+'</td><td><font size="3" color="black">'+str(rl[1])+'</td>'
            output += '<td><font size="3" color="black">'+str(rl[2])+'</td><td><font size="3" color="black">'+str(rl[3])+'</td>'
            output += '<td><font size="3" color="black">'+str(rl[4])+'</td><td><font size="3" color="black">'+str(quality[0])+'</td>'
            output += '<td><font size="3" color="black">'+str(quality[1])+'</td><td><font size="3" color="black">'+str(quality[2])+'</td>'
            output += '<td><font size="3" color="black">'+str(quality[3])+'</td><td><font size="3" color="black">'+str(quality[4])+'</td>'
        output += "</table><br/><br/><br/><br/>"    
        context= {'data':output}
        return render(request, 'index.html', context)   

def AdminLoginAction(request):
    if request.method == 'POST':
        global username
        username = request.POST.get('username', False)
        password = request.POST.get('password', False)
        if username == 'admin' and password == 'admin':
            output = 'Welcome '+username
            context= {'data':output}
            return render(request, "AdminScreen.html", context)
        if status == 'none':
            context= {'data':'Invalid login details'}
            return render(request, 'AdminLogin.html', context)

