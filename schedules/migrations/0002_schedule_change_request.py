import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("schedules", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="ScheduleChangeRequest",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("raison", models.TextField(verbose_name="Raison de la demande")),
                ("nouveau_jour", models.PositiveSmallIntegerField(blank=True, choices=[(1, "Lundi"), (2, "Mardi"), (3, "Mercredi"), (4, "Jeudi"), (5, "Vendredi"), (6, "Samedi")], null=True, verbose_name="Nouveau jour")),
                ("nouvelle_heure_debut", models.TimeField(blank=True, null=True)),
                ("nouvelle_heure_fin", models.TimeField(blank=True, null=True)),
                ("nouvelle_salle", models.CharField(blank=True, max_length=50)),
                ("statut", models.CharField(choices=[("EN_ATTENTE", "En attente"), ("APPROUVEE", "Approuvée"), ("REFUSEE", "Refusée")], default="EN_ATTENTE", max_length=20)),
                ("commentaire", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("enseignant", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="demandes_changement_edt", to="core.teacher")),
                ("seance", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="demandes_changement", to="schedules.seance")),
                ("traite_par", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="demandes_edt_traitees", to=settings.AUTH_USER_MODEL)),
            ],
            options={
                "verbose_name": "Demande de changement d'emploi du temps",
                "verbose_name_plural": "Demandes de changement d'emploi du temps",
                "ordering": ["-created_at"],
            },
        ),
    ]
