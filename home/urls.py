from django.urls import path
from . import views

urlpatterns = [
    # URL pattern for the homepage view. Naming the URL 'home' allows the app
    # to reference using it throughout our templates using Django template tags
    # without hardcoding the URL.
    path('', views.index, name='home'),
]