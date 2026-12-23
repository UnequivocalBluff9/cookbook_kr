from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Q
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CommentForm, RecipeForm, TasteVoteForm
from .models import Category, Comment, Recipe, TasteVote


def _can_manage_object(user, obj):
    return user.is_authenticated and (obj.author == user or user.is_staff or user.is_superuser)


def recipe_list(request):
    recipes = (
        Recipe.objects.select_related("category", "author")
        .prefetch_related("ingredients", "favorites")
        .annotate(
            avg_rating=Avg("comments__rating"),
            comments_count=Count("comments", distinct=True),
            tasty_count=Count("taste_votes", filter=Q(taste_votes__tasty=True), distinct=True),
            not_tasty_count=Count("taste_votes", filter=Q(taste_votes__tasty=False), distinct=True),
        )
    )

    query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "").strip()
    max_time = request.GET.get("max_time", "").strip()
    sort = request.GET.get("sort", "new").strip()

    if query:
        recipes = recipes.filter(
            Q(title__icontains=query)
            | Q(short_description__icontains=query)
            | Q(ingredients__name__icontains=query)
        ).distinct()

    if category_slug:
        recipes = recipes.filter(category__slug=category_slug)

    if max_time.isdigit() and int(max_time) > 0:
        recipes = recipes.filter(cooking_time__lte=int(max_time))

    sort_map = {
        "new": "-created_at",
        "old": "created_at",
        "fast": "cooking_time",
        "rating": "-avg_rating",
    }
    recipes = recipes.order_by(sort_map.get(sort, "-created_at"), "-id")

    paginator = Paginator(recipes, 6)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "categories": Category.objects.annotate(recipes_count=Count("recipes")),
        "query": query,
        "selected_category": category_slug,
        "max_time": max_time,
        "sort": sort,
    }
    return render(request, "recipes/recipe_list.html", context)


def recipe_detail(request, pk):
    recipe = get_object_or_404(
        Recipe.objects.select_related("category", "author")
        .prefetch_related("ingredients", "favorites", "comments__author")
        .annotate(
            avg_rating=Avg("comments__rating"),
            tasty_count=Count("taste_votes", filter=Q(taste_votes__tasty=True), distinct=True),
            not_tasty_count=Count("taste_votes", filter=Q(taste_votes__tasty=False), distinct=True),
        ),
        pk=pk,
    )
    comments = recipe.comments.all()
    form = CommentForm()
    is_favorite = request.user.is_authenticated and request.user in recipe.favorites.all()
    current_vote = None
    taste_form = TasteVoteForm()
    if request.user.is_authenticated:
        current_vote = TasteVote.objects.filter(recipe=recipe, user=request.user).first()
        if current_vote is not None:
            taste_form = TasteVoteForm(
                initial={"tasty": "true" if current_vote.tasty else "false"}
            )

    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.error(request, "Войдите в аккаунт, чтобы оставлять комментарии.")
            return redirect("login")
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.recipe = recipe
            comment.author = request.user
            comment.save()
            messages.success(request, "Комментарий добавлен.")
            return redirect("recipes:detail", pk=recipe.pk)

    return render(
        request,
        "recipes/recipe_detail.html",
        {
            "recipe": recipe,
            "comments": comments,
            "form": form,
            "is_favorite": is_favorite,
            "taste_form": taste_form,
            "current_vote": current_vote,
        },
    )


@login_required
def toggle_favorite(request, pk):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    recipe = get_object_or_404(Recipe, pk=pk)
    if request.user in recipe.favorites.all():
        recipe.favorites.remove(request.user)
        messages.info(request, "Рецепт убран из избранного.")
    else:
        recipe.favorites.add(request.user)
        messages.success(request, "Рецепт добавлен в избранное.")
    return redirect("recipes:detail", pk=recipe.pk)


@login_required
def favorite_list(request):
    recipes = (
        request.user.favorite_recipes.select_related("category", "author")
        .prefetch_related("ingredients")
        .annotate(
            avg_rating=Avg("comments__rating"),
            tasty_count=Count("taste_votes", filter=Q(taste_votes__tasty=True), distinct=True),
            not_tasty_count=Count("taste_votes", filter=Q(taste_votes__tasty=False), distinct=True),
        )
    )
    return render(request, "recipes/favorite_list.html", {"recipes": recipes})


@login_required
def vote_taste(request, pk):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    recipe = get_object_or_404(Recipe, pk=pk)
    current_vote = TasteVote.objects.filter(recipe=recipe, user=request.user).first()
    initial = {}
    if current_vote is not None:
        initial["tasty"] = "true" if current_vote.tasty else "false"
    form = TasteVoteForm(request.POST, initial=initial)
    if form.is_valid():
        TasteVote.objects.update_or_create(
            recipe=recipe,
            user=request.user,
            defaults={"tasty": form.cleaned_data["tasty"]},
        )
        messages.success(request, "Ваша оценка сохранена.")
    else:
        messages.error(request, "Выберите «вкусно» или «не вкусно».")
    return redirect("recipes:detail", pk=recipe.pk)


@login_required
def recipe_create(request):
    if request.method == "POST":
        form = RecipeForm(request.POST, request.FILES)
        if form.is_valid():
            recipe = form.save(commit=False)
            recipe.author = request.user
            recipe.save()
            form.save_m2m()
            messages.success(request, "Рецепт успешно добавлен.")
            return redirect("recipes:detail", pk=recipe.pk)
    else:
        form = RecipeForm()
    return render(request, "recipes/recipe_form.html", {"form": form, "title": "Добавить рецепт"})


@login_required
def recipe_update(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if not _can_manage_object(request.user, recipe):
        messages.error(request, "Недостаточно прав для редактирования этого рецепта.")
        return redirect("recipes:detail", pk=recipe.pk)

    if request.method == "POST":
        form = RecipeForm(request.POST, request.FILES, instance=recipe)
        if form.is_valid():
            form.save()
            messages.success(request, "Рецепт обновлён.")
            return redirect("recipes:detail", pk=recipe.pk)
    else:
        form = RecipeForm(instance=recipe)
    return render(request, "recipes/recipe_form.html", {"form": form, "title": "Редактировать рецепт"})


@login_required
def recipe_delete(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if not _can_manage_object(request.user, recipe):
        messages.error(request, "Недостаточно прав для удаления этого рецепта.")
        return redirect("recipes:detail", pk=recipe.pk)

    if request.method == "POST":
        recipe.delete()
        messages.success(request, "Рецепт удалён.")
        return redirect("recipes:list")
    return render(request, "recipes/recipe_confirm_delete.html", {"recipe": recipe})


@login_required
def comment_delete(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    recipe_pk = comment.recipe_id
    if not _can_manage_object(request.user, comment):
        messages.error(request, "Удалять можно только свой комментарий.")
        return redirect("recipes:detail", pk=recipe_pk)

    if request.method == "POST":
        comment.delete()
        messages.success(request, "Комментарий удалён.")
    return redirect("recipes:detail", pk=recipe_pk)


def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Регистрация прошла успешно.")
            return redirect("recipes:list")
    else:
        form = UserCreationForm()
    return render(request, "registration/register.html", {"form": form})