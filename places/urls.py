from django.urls import path
from . import views

app_name = 'places'

urlpatterns = [
    path('', views.place_list, name='place_list'),
    path('segnala/', views.suggest_place, name='suggest_place'),
    path('<int:pk>/', views.place_detail, name='place_detail'),
    path('<int:pk>/review/', views.add_review, name='add_review'),
]