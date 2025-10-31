
from django.contrib import admin
from django.urls import path, include

from apps import views

urlpatterns = [
    # path('admin/', admin.site.urls),


    path('', views.login_view, name='login'),


    path('dashboard/', views.dashboard, name='dashboard'),

]


#CATEGORY ---------------------------------------------------------
urlpatterns += [

    path('category/add/', views.add_category, name='add_category'),

    path('categories/edit/<int:pk>/', views.edit_category, name='edit_category'),
    path('categories/list', views.category_list, name='category_list'),

    path('categories/delete/<int:pk>/', views.delete_category, name='delete_category'),

]




#PRODUCT -------------------------------------------------------------
urlpatterns += [

    path('product/add/', views.add_product, name='add_product'),

    path('products/', views.product_list, name='product_list'),
    path('products/edit/<int:pk>/', views.edit_product, name='edit_product'),
    path('products/delete/<int:pk>/', views.delete_product, name='delete_product'),
]



#STOCK --------------------------------------------------------------------
urlpatterns += [
    path('stockout/add/', views.add_stock_out, name='add_stock_out'),

    path('stockin/add/', views.add_stock_in, name='add_stock_in'),

    path('history/', views.stock_history, name='stock_history'),
]