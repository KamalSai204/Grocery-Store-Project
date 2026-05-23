from django.urls import path
from . import views

urlpatterns = [

    path('', views.product_list, name='product_list'),

    path('add/', views.add_product, name='add_product'),

    path('edit/<int:id>/', views.edit_product, name='edit_product'),

    path('delete/<int:id>/', views.delete_product, name='delete_product'),

    path('billing/', views.billing, name='billing'),
    path('sales/', views.sales_report, name='sales_report'),
    path('login/', views.user_login, name='login'),

path('logout/', views.user_logout, name='logout'),
path('invoice/<int:bill_id>/',
     views.generate_invoice,
     name='generate_invoice'),
path('dashboard/',
     views.dashboard,
     name='dashboard'),
path(
    'sales/',
    views.sales_report,
    name='sales_report'
),
path(
    'login/',
    views.user_login,
    name='login'
),
]