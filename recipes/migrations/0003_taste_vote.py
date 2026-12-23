from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("recipes", "0002_recipe_favorites_comment"),
    ]

    operations = [
        migrations.CreateModel(
            name="TasteVote",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("tasty", models.BooleanField(default=True, verbose_name="Вкусно")),
                ("recipe", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="taste_votes", to="recipes.recipe", verbose_name="Рецепт")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="taste_votes", to=settings.AUTH_USER_MODEL, verbose_name="Пользователь")),
            ],
            options={
                "verbose_name": "Оценка вкуса",
                "verbose_name_plural": "Оценки вкуса",
            },
        ),
        migrations.AddConstraint(
            model_name="tastevote",
            constraint=models.UniqueConstraint(fields=("recipe", "user"), name="unique_taste_vote_per_user_recipe"),
        ),
        migrations.AddField(
            model_name="recipe",
            name="taste_voters",
            field=models.ManyToManyField(blank=True, related_name="taste_rated_recipes", through="recipes.TasteVote", through_fields=("recipe", "user"), to=settings.AUTH_USER_MODEL, verbose_name="Оценившие вкус"),
        ),
    ]
