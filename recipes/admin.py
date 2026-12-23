from django.contrib import admin
from .models import Category, Comment, Ingredient, Recipe, TasteVote


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "category", "author", "cooking_time", "created_at")
    list_filter = ("category", "created_at")
    search_fields = ("title", "short_description", "instructions")


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("id", "recipe", "author", "rating", "created_at")
    list_filter = ("rating", "created_at")


@admin.register(TasteVote)
class TasteVoteAdmin(admin.ModelAdmin):
    list_display = ("id", "recipe", "user", "tasty")
    list_filter = ("tasty",)