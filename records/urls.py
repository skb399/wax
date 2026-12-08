from django.urls import path
from . import views

urlpatterns = [
    # URL pattern for displaying all active records in the catalogue.
    path('', views.all_records, name='records'),
]