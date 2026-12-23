from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Category(models.Model):
    name = models.CharField("Категория", max_length=100, unique=True)
    slug = models.SlugField("URL-слаг", max_length=100, unique=True)

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Ingredient(models.Model):
    name = models.CharField("Ингредиент", max_length=100, unique=True)

    class Meta:
        verbose_name = "Ингредиент"
        verbose_name_plural = "Ингредиенты"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Recipe(models.Model):
    title = models.CharField("Название блюда", max_length=200)
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recipes",
        verbose_name="Категория",
    )
    ingredients = models.ManyToManyField(
        Ingredient,
        blank=True,
        related_name="recipes",
        verbose_name="Ингредиенты",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="recipes",
        verbose_name="Автор",
    )
    favorites = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name="favorite_recipes",
        verbose_name="В избранном у пользователей",
    )
    taste_voters = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through="TasteVote",
        through_fields=("recipe", "user"),
        blank=True,
        related_name="taste_rated_recipes",
        verbose_name="Оценившие вкус",
    )
    short_description = models.TextField("Краткое описание", blank=True)
    instructions = models.TextField("Приготовление")
    cooking_time = models.PositiveIntegerField("Время приготовления (мин)", default=30)
    image = models.ImageField("Фотография блюда", upload_to="recipes/", blank=True, null=True)
    created_at = models.DateTimeField("Дата добавления", auto_now_add=True)

    class Meta:
        verbose_name = "Рецепт"
        verbose_name_plural = "Рецепты"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class TasteVote(models.Model):
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name="taste_votes",
        verbose_name="Рецепт",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="taste_votes",
        verbose_name="Пользователь",
    )
    tasty = models.BooleanField("Вкусно", default=True)

    class Meta:
        verbose_name = "Оценка вкуса"
        verbose_name_plural = "Оценки вкуса"
        constraints = [
            models.UniqueConstraint(fields=["recipe", "user"], name="unique_taste_vote_per_user_recipe"),
        ]

    def __str__(self):
        opinion = "вкусно" if self.tasty else "не вкусно"
        return f"{self.user} — {self.recipe}: {opinion}"


class Comment(models.Model):
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="Рецепт",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="recipe_comments",
        verbose_name="Автор комментария",
    )
    rating = models.PositiveSmallIntegerField(
        "Оценка (1-5)",
        default=5,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    text = models.TextField("Комментарий")
    created_at = models.DateTimeField("Дата отзыва", auto_now_add=True)

    class Meta:
        verbose_name = "Комментарий"
        verbose_name_plural = "Комментарии"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.author} — {self.recipe} ({self.rating}/5)"