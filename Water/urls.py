from django.urls import path

from . import views

urlpatterns = [path("index.html", views.index, name="index"),
	       path('AdminLogin', views.AdminLogin, name="AdminLogin"),
	       path('AdminLoginAction', views.AdminLoginAction, name="AdminLoginAction"),	   
	       path('AllocateWater', views.AllocateWater, name="AllocateWater"),
	       path('AllocateWaterAction', views.AllocateWaterAction, name="AllocateWaterAction"),
	       path('GenerateBill', views.GenerateBill, name="GenerateBill"),	
	       path('GenerateBillAction', views.GenerateBillAction, name="GenerateBillAction"),
	       path('AcceptPayment', views.AcceptPayment, name="AcceptPayment"),	
	       path('PaymentAction', views.PaymentAction, name="PaymentAction"),	
	       path('AccessAllocation', views.AccessAllocation, name="AccessAllocation"),	
	       path('ViewBill', views.ViewBill, name="ViewBill"),
	       path('ViewBillAction', views.ViewBillAction, name="ViewBillAction"),
	       path('AccessAllocation', views.AccessAllocation, name="AccessAllocation"),
]