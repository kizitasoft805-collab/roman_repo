from django.urls import path
from .views import finance_home, OfferingsCreateView, OfferingsListView, OfferingsUpdateView, OfferingsDeleteView

from . import views

urlpatterns = [
    path('finance/', finance_home, name='finance_home'),
    path('offerings/create/', OfferingsCreateView.as_view(), name='offerings_create'),
    path('offerings/list/', OfferingsListView.as_view(), name='offerings_list'),
    path('offerings/update/<int:pk>/', OfferingsUpdateView.as_view(), name='offerings_update'),
    path('offerings/delete/<int:pk>/', OfferingsDeleteView.as_view(), name='offerings_delete'),
    path('tithes/create/', views.create_multiple_tithes, name='create_tithe'),
    path('tithes/update/<int:tithe_id>/', views.create_or_update_tithe, name='update_tithe'),
    path('tithes/', views.tithe_list, name='tithe_list'),
    path('tithes/delete/<int:tithe_id>/', views.delete_tithe, name='delete_tithe'),
    path('facility-renting/create/', views.facility_renting_create, name='facility_renting_create'),
    path('facility-renting/<int:pk>/update/', views.facility_renting_update, name='facility_renting_update'),
    path('facility-renting/list/', views.facility_renting_list, name='facility_renting_list'),
    path('facility-renting/delete/<int:pk>/', views.facility_renting_delete, name='facility_renting_delete'),
    path('special-contributions/create/', views.special_contribution_form, name='special_contribution_create'),
    path('special-contributions/<int:pk>/edit/', views.special_contribution_form, name='special_contribution_update'),
    path('special-contributions/<int:pk>/delete/', views.special_contribution_delete, name='special_contribution_delete'),
    path('special-contributions/list/', views.special_contribution_list, name='special_contribution_list'),
    path('special-contributions/<int:contribution_id>/donation-item-fund/new/', 
         views.donation_item_fund_form, 
         name='donation_item_fund_create'),

    path('special-contributions/<int:contribution_id>/donation-item-fund/<int:pk>/edit/', 
         views.donation_item_fund_form, 
         name='donation_item_fund_update'),
    path('special-contributions/<int:contribution_id>/donation-item-funds/', 
         views.donation_item_fund_list, 
         name='donation_item_fund_list'),
    path('special-contributions/<int:contribution_id>/donation-item-fund/<int:pk>/delete/', 
         views.donation_item_fund_delete, 
         name='donation_item_fund_delete'),
    path('donation-item-funds/all/', views.all_donation_item_funds, name='all_donation_item_funds'),
]
