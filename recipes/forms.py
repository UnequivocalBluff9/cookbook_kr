from django import forms
from .models import Comment, Recipe


class RecipeForm(forms.ModelForm):
    class Meta:
        model = Recipe
        fields = [
            "title",
            "category",
            "ingredients",
            "cooking_time",
            "image",
            "short_description",
            "instructions",
        ]
        widgets = {
            "ingredients": forms.CheckboxSelectMultiple(),
            "short_description": forms.Textarea(attrs={"rows": 2}),
            "instructions": forms.Textarea(attrs={"rows": 6}),
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if len(title) < 3:
            raise forms.ValidationError("Название рецепта должно быть не короче 3 символов.")
        return title

    def clean_cooking_time(self):
        minutes = self.cleaned_data["cooking_time"]
        if minutes <= 0 or minutes > 1440:
            raise forms.ValidationError("Укажите время приготовления от 1 до 1440 минут.")
        return minutes

    def clean_instructions(self):
        text = self.cleaned_data["instructions"].strip()
        if len(text) < 10:
            raise forms.ValidationError("Опишите способ приготовления подробнее (минимум 10 символов).")
        return text


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["rating", "text"]
        widgets = {
            "text": forms.Textarea(attrs={"rows": 3, "placeholder": "Напишите отзыв о блюде..."}),
        }

    def clean_text(self):
        text = self.cleaned_data["text"].strip()
        if len(text) < 2:
            raise forms.ValidationError("Комментарий не может быть пустым.")
        return text


class TasteVoteForm(forms.Form):
    tasty = forms.TypedChoiceField(
        choices=(("true", "Вкусно"), ("false", "Не вкусно")),
        coerce=lambda value: value == "true",
        widget=forms.RadioSelect,
        label="Ваша оценка",
    )