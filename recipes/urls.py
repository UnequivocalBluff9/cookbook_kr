from django.urls import path
from . import views

app_name = "recipes"

urlpatterns = [
    path("", views.recipe_list, name="list"),
    path("favorites/", views.favorite_list, name="favorites"),
    path("recipe/<int:pk>/", views.recipe_detail, name="detail"),
    path("recipe/<int:pk>/favorite/", views.toggle_favorite, name="toggle_favorite"),
    path("recipe/<int:pk>/taste-vote/", views.vote_taste, name="vote_taste"),
    path("recipe/create/", views.recipe_create, name="create"),
    path("recipe/<int:pk>/edit/", views.recipe_update, name="update"),
    path("recipe/<int:pk>/delete/", views.recipe_delete, name="delete"),
    path("comment/<int:pk>/delete/", views.comment_delete, name="comment_delete"),
    path("register/", views.register, name="register"),
]