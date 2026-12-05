from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("coop", "0002_farmer_registered_by"),
    ]

    operations = [
        migrations.AlterField(
            model_name="crop",
            name="unit",
            field=models.CharField(
                choices=[
                    ("KG", "Kilogram (kg)"),
                    ("BAG", "Bag"),
                    ("BUNCH", "Bunch"),
                    ("CARTON", "Carton"),
                    ("DOZEN", "Dozen"),
                ],
                default="KG",
                max_length=10,
            ),
        ),
    ]