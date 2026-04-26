from django.urls import path
from . import views

app_name = 'events'

urlpatterns = [
    path('', views.event_list, name='event_list'),
    path('crea/', views.event_create, name='event_create'),
    path('<int:pk>/', views.event_detail, name='event_detail'),
    path('<int:pk>/richiedi/', views.request_participation, name='request_participation'),
    path('<int:pk>/gestisci/', views.manage_requests, name='manage_requests'),
    path('richiesta/<int:request_pk>/accetta/', views.accept_request, name='accept_request'),
    path('richiesta/<int:request_pk>/rifiuta/', views.reject_request, name='reject_request'),
]