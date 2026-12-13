from django.urls import path
from . import views

urlpatterns = [
    # URL pattern for viewing the shopping bag page.
    path('', views.view_bag, name='view_bag'),
]