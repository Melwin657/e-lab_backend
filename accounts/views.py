from rest_framework import generics, permissions
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Etablissement
from .serializers import (
    ConnexionSerializer,
    EtablissementSerializer,
    InscriptionSerializer,
    UtilisateurSerializer,
)


class InscriptionView(generics.CreateAPIView):
    serializer_class = InscriptionSerializer
    permission_classes = [permissions.AllowAny]


class ConnexionView(TokenObtainPairView):
    serializer_class = ConnexionSerializer


class ProfilView(generics.RetrieveAPIView):
    serializer_class = UtilisateurSerializer

    def get_object(self):
        return self.request.user


class EtablissementListView(generics.ListAPIView):
    queryset = Etablissement.objects.order_by("nom")
    serializer_class = EtablissementSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None