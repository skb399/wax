from django.urls import path
from . import views

urlpatterns = [
    # URL pattern for displaying all active records in the catalogue.
    path('', views.all_records, name='records'),
    # URL pattern for displaying the details of an individual active record,
    # which is identified by its slug.
    path('<slug:slug>/', views.record_detail, name='record_detail')
]