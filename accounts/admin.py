from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Etablissement, Utilisateur


@admin.register(Etablissement)
class EtablissementAdmin(admin.ModelAdmin):
    list_display = ("nom", "ville")


@admin.register(Utilisateur)
class UtilisateurAdmin(UserAdmin):
    list_display = ("username", "email", "role", "est_valide", "is_staff")
    list_filter = UserAdmin.list_filter + ("role", "est_valide")
    fieldsets = UserAdmin.fieldsets + (
        ("E-Lab", {"fields": ("role", "est_valide", "matricule", "etablissement")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Informations E-Lab", {"fields": ("email", "role", "matricule", "etablissement")}),
    )