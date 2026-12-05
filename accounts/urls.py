from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from . import views

app_name = "accounts"

urlpatterns = [
    path("inscription/", views.InscriptionView.as_view(), name="inscription"),
    path("connexion/", views.ConnexionView.as_view(), name="connexion"),
    path("rafraichir/", TokenRefreshView.as_view(), name="rafraichir"),
    path("profil/", views.ProfilView.as_view(), name="profil"),
    path("etablissements/", views.EtablissementListView.as_view(), name="etablissements"),
]