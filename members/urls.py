# members/urls.py

from django.urls import path
from .views import create_or_update_church_member, church_member_list, update_church_member
from . import views

urlpatterns = [
    path('create/', create_or_update_church_member, name='create_church_member'),
    path('members/home/view/', views.members_home, name='members_home'),  # New Home Page
    path('list/', church_member_list, name='church_member_list'),
    path('inactive/list/', views.inactive_church_member_list, name='inactive_church_member_list'),
    path('delete/<int:pk>/', views.delete_church_member, name='delete_church_member'),
    path('update/<int:pk>/', update_church_member, name='update_church_member'),
    path('members/<int:pk>/upload-passport/', views.upload_passport, name='upload_passport'),
    path('members/<int:pk>/detail/', views.church_member_detail, name='church_member_detail'),
    path('register/', views.register_church_member, name='register_church_member'),
    path('congratulations/<int:member_id>/', views.congratulations, name='congratulations'),
    path('agree-to-terms/<int:member_id>/', views.agree_to_terms, name='agree_to_terms'),
    path('details/<int:member_id>/', views.view_member_details, name='view_member_details'),
    path('pending/', views.pending_church_members, name='pending_church_members'),
    path('approve/<int:pk>/', views.approve_church_member, name='approve_church_member'),
]
