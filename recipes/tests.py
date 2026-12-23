from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Recipe, TasteVote


class TasteVoteTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(username="cook", password="test-password")
        self.recipe = Recipe.objects.create(
            title="Овощной суп",
            author=self.user,
            instructions="Сварить овощи в воде.",
        )
        self.url = reverse("recipes:vote_taste", args=[self.recipe.pk])
        self.client.force_login(self.user)

    def test_user_can_create_and_change_taste_vote(self):
        response = self.client.post(self.url, {"tasty": "true"})
        self.assertRedirects(response, reverse("recipes:detail", args=[self.recipe.pk]))
        vote = TasteVote.objects.get(recipe=self.recipe, user=self.user)
        self.assertTrue(vote.tasty)

        self.client.post(self.url, {"tasty": "false"})
        vote.refresh_from_db()
        self.assertFalse(vote.tasty)
        self.assertEqual(TasteVote.objects.filter(recipe=self.recipe, user=self.user).count(), 1)

    def test_invalid_vote_is_not_saved(self):
        self.client.post(self.url, {"tasty": "unknown"})
        self.assertFalse(TasteVote.objects.filter(recipe=self.recipe, user=self.user).exists())

    def test_vote_endpoint_accepts_only_post(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 405)
