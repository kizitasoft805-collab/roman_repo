# settings/urls.py

from django.urls import path
from .views import create_year, year_list, update_year, delete_year, set_church_location, location_list, update_church_location, view_church_location, delete_church_location, create_apostolic_movement

from . import views

urlpatterns = [
    path('create_year/', create_year, name='create_year'),
    path('year_list/', year_list, name='year_list'),
    path('settings/home/view/', views.settings_home, name='settings_home'),
    path('update_year/<int:pk>/', update_year, name='update_year'),
    path('delete_year/<int:pk>/', delete_year, name='delete_year'),
    path("zones/create/", views.create_or_update_zone, name="create_zone"),
    path("zones/update/<int:zone_id>/", views.create_or_update_zone, name="update_zone"),
    path("zones/list/", views.zone_list, name="zone_list"),
    path("zones/delete/<int:zone_id>/", views.delete_zone, name="delete_zone"),  # DELETE Zone
    path("zones/detail/<int:pk>/", views.zone_detail, name="zone_detail"),  # ✅ NEW URL
    path("community/create/", views.create_update_community, name="create_community"),
    path("community/update/<int:community_id>/", views.create_update_community, name="update_community"),
    path("communities/list/", views.community_list, name="community_list"),
    path("community/delete/<int:community_id>/", views.delete_community, name="delete_community"),
    path("community/<int:community_id>/", views.community_detail, name="community_detail"),
    path("set-church-location/", set_church_location, name="set_church_location"),
    path("church-map/", location_list, name="location_list"),
    path("update-church-location/", update_church_location, name="update_church_location"),
    path("church-location/view/", view_church_location, name="view_church_location"),
    path("church-location/delete/", delete_church_location, name="delete_church_location"),
    path('apostolic-movements/create/', create_apostolic_movement, name='create_apostolic_movement'),
    path('apostolic-movements/', views.apostolic_movement_list, name='apostolic_movement_list'),
    path('apostolic-movements/update/<int:movement_id>/', views.update_apostolic_movement, name='update_apostolic_movement'),
    path('apostolic-movements/delete/<int:movement_id>/', views.delete_apostolic_movement, name='delete_apostolic_movement'),
]
