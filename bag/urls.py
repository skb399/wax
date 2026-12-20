from django.urls import path
from . import views

urlpatterns = [
    # URL pattern for viewing the shopping bag page.
    path('', views.view_bag, name='view_bag'),
    # URL pattern for adding a record to the shopping bag.
    path('add/<int:record_id>/', views.add_to_bag, name='add_to_bag'),
    # URL pattern for adjusting the quantity of a record in the shopping bag.
    path('adjust/<int:record_id>/', views.adjust_bag, name='adjust_bag'),
]