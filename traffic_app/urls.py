from django.urls import path
from . import views

urlpatterns = [
    path('',         views.home,        name='home'),
    path('train/',   views.train_model, name='train_model'),
    path('stats/',   views.statistics,  name='statistics'),
    path('predict/', views.predict,     name='predict'),
    path('graphs/',  views.graphs,      name='graphs'),
    path('map/',     views.map_view,    name='map_view'),
]
