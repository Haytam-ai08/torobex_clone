from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Auth
    path('login/', auth_views.LoginView.as_view(template_name='colis/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('signup/', views.signup, name='signup'),

    # Dashboard
    path('', views.dashboard, name='dashboard'),
    path('statistiques/', views.statistiques, name='statistiques'),

    # Colis CRUD
    path('colis/', views.colis_list, name='colis_list'),
    path('colis/nouveau/', views.colis_create, name='colis_create'),
    path('colis/<int:pk>/', views.colis_detail, name='colis_detail'),
    path('colis/<int:pk>/modifier/', views.colis_update, name='colis_update'),
    path('colis/<int:pk>/supprimer/', views.colis_delete, name='colis_delete'),

    # Ramassage
    path('ramassage/', views.ramassage, name='ramassage'),

    # Documents
    path('bons-livraison/', views.bons_livraison_list, name='bons_livraison_list'),
    path('colis/<int:pk>/bon-livraison/', views.bon_livraison_detail, name='bon_livraison_detail'),
    path('bon-retour/', views.bon_retour_list, name='bon_retour_list'),
    path('factures/', views.factures_list, name='factures_list'),
    path('factures/<int:pk>/', views.facture_detail, name='facture_detail'),
]
