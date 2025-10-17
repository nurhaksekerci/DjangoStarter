from django.urls import path
from .views import index

app_name = 'webui'

urlpatterns = [
    path('', index, name='index'),
    
]
