from django.urls import reverse

from core.testutils import MediaTestCase, image_file

from .models import Actor


class ActorTests(MediaTestCase):
    def test_search_partial_case_insensitive(self):                           # check 7
        self.make_actor("Ryan Cole")
        self.make_actor("Lily Monroe")
        res = self.client.get(reverse("actors:actor_list"), {"q": "MONRO"})
        self.assertEqual([a.name for a in res.context["actors"]], ["Lily Monroe"])
        res = self.client.get(reverse("actors:actor_list"), {"q": "nobody"})
        self.assertContains(res, "No actors match")

    def test_six_actors_per_page(self):
        for i in range(1, 9):  # 8 actors -> pages of 6 and 2
            self.make_actor(f"Actor {i}")
        url = reverse("actors:actor_list")
        page1 = self.client.get(url)
        self.assertEqual(len(page1.context["actors"]), 6)
        self.assertContains(page1, "Next")
        page2 = self.client.get(url, {"page": 2})
        self.assertEqual([a.name for a in page2.context["actors"]], ["Actor 7", "Actor 8"])
        self.assertContains(page2, "7.")  # numbering continues on the next page

    def test_empty_state(self):
        self.assertContains(self.client.get(reverse("actors:actor_list")), "No actors yet")

    def test_create_actor(self):                                              # check 11
        self.login_admin()
        res = self.client.post(reverse("actors:actor_create"),
                               {"name": "Eva  Grant", "bio": "An actor.", "avatar": image_file("eva.png", (50, 50))})
        actor = Actor.objects.get()
        self.assertRedirects(res, actor.get_absolute_url())
        self.assertEqual(actor.name, "Eva Grant")
        self.assertTrue(actor.avatar.name.startswith("actors/"))

    def test_create_actor_validation(self):
        self.login_admin()
        res = self.client.post(reverse("actors:actor_create"), {"name": "", "bio": ""})
        self.assertContains(res, "Enter the actor&#x27;s name.")
        self.assertContains(res, "Write a short biography.")
        self.assertEqual(Actor.objects.count(), 0)

    def test_edit_actor_and_avatar(self):                                     # check 12
        self.login_admin()
        actor = self.make_actor()
        res = self.client.post(reverse("actors:actor_edit", args=[actor.pk]),
                               {"name": "Ryan J. Cole", "bio": "New bio.", "avatar": image_file("new.png", (50, 50))})
        self.assertRedirects(res, actor.get_absolute_url())
        actor.refresh_from_db()
        self.assertEqual((actor.name, actor.bio), ("Ryan J. Cole", "New bio."))
        self.assertIn("new", actor.avatar.name)

    def test_delete_needs_confirmation_and_post(self):                        # check 13
        self.login_admin()
        actor = self.make_actor()
        movie = self.make_movie(cast=[actor])
        url = reverse("actors:actor_delete", args=[actor.pk])
        res = self.client.get(url)
        self.assertContains(res, "Delete this actor?")
        self.assertContains(res, actor.name)
        self.assertTrue(Actor.objects.filter(pk=actor.pk).exists())
        self.assertRedirects(self.client.post(url), reverse("actors:actor_list"))
        self.assertFalse(Actor.objects.filter(pk=actor.pk).exists())
        self.assertEqual(movie.cast.count(), 0)                               # the movie stays

    def test_actor_to_movie_navigation(self):                                 # check 18
        actor = self.make_actor()
        movie = self.make_movie(cast=[actor])
        res = self.client.get(actor.get_absolute_url())
        self.assertContains(res, movie.get_absolute_url())
        self.assertContains(res, "1 movie")

    def test_director_page(self):
        director = self.make_director()
        movie = self.make_movie()
        movie.director = director
        movie.save()
        res = self.client.get(director.get_absolute_url())
        self.assertContains(res, "Director")
        self.assertContains(res, movie.get_absolute_url())
        self.assertContains(self.client.get(movie.get_absolute_url()), director.get_absolute_url())
