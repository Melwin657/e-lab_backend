from django.contrib import admin

from .models import (
    Classe,
    CompteRendu,
    Experience,
    Materiel,
    Participation,
    Reactif,
    Tentative,
    TP,
)


@admin.register(TP)
class TPAdmin(admin.ModelAdmin):
    list_display = ("titre", "code", "professeur", "date_limite", "actif")
    readonly_fields = ("code",)


admin.site.register(
    [Classe, Reactif, Materiel, Experience, Participation, Tentative, CompteRendu]
)
