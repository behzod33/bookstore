from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [
    path('sign-up/', views.UserProfileView.as_view(), name='sign-up'),
    path('details/', views.UserProfileDetails.as_view(), name='user-details'),
]

html_urlpatterns = [
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('sign-up/', views.sign_up, name='site_sign_up'),
    path('wallet/', views.wallet, name='wallet'),
]
