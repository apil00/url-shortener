from django.urls import path
from . import views

app_name = 'shortener'

urlpatterns = [
    path('', views.url_home, name='url_home'),
    path('<str:short_code>/', views.redirect_to_original, name='redirect'),
]