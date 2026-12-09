"""Exercise language persistence, catalog localization and both search alphabets."""

from django.contrib.auth import get_user_model
import ast
import re
from pathlib import Path

from django.conf import settings
from django.test import Client, TestCase
from django.urls import reverse
from django.utils.translation import override

from actors.models import Actor
from movies.localization import CONTENT, UI, text
from movies.models import Movie


class LanguageTests(TestCase):
    def setUp(self):
        self.admin = get_user_model().objects.create_user(username="test_admin", is_staff=True)
        self.client.force_login(self.admin)
        self.movie = Movie.objects.create(
            title="Interstellar", description="Original English description.",
            release_year=2014, runtime_minutes=169, category="Science Fiction",
            age_rating="PG-13", featured_image="movies/poster.jpg",
        )
        self.actor = Actor.objects.create(
            name="Leonardo DiCaprio", bio="Original English biography.", avatar="actors/photo.jpg"
        )
        self.movie.cast.add(self.actor)

    def arabic(self):
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "ar"

    def test_language_cookie_preserves_location_and_switches_back(self):
        target = reverse("movie_list") + "?category=Science+Fiction&sort=imdb"
        response = self.client.post(reverse("set_language"), {"language": "ar", "next": target})
        self.assertRedirects(response, target, fetch_redirect_response=False)
        self.assertEqual(response.cookies[settings.LANGUAGE_COOKIE_NAME].value, "ar")
        self.assertEqual(response.cookies[settings.LANGUAGE_COOKIE_NAME]["max-age"], 31536000)
        arabic = self.client.get(target)
        self.assertContains(arabic, '<html lang="ar" dir="rtl">')
        self.assertContains(arabic, ">الرئيسية</a>")
        self.assertContains(arabic, "خيال علمي")
        self.client.post(reverse("set_language"), {"language": "en", "next": target})
        english = self.client.get(target)
        self.assertContains(english, '<html lang="en" dir="ltr">')
        self.assertContains(english, ">Home</a>")

    def test_arabic_content_and_english_originals_do_not_change_database(self):
        self.arabic()
        detail = self.client.get(reverse("movie_detail", args=[self.movie.pk]))
        self.assertContains(detail, 'lang="en" dir="ltr">Interstellar</bdi>')
        self.assertContains(detail, "قصة الفيلم")
        preview = self.client.get(reverse("movie_preview", args=[self.movie.pk])).json()
        self.assertEqual(preview["title"], "Interstellar")
        self.assertEqual(preview["original_title"], "Interstellar")
        self.assertEqual(preview["category"], "خيال علمي")
        self.assertEqual(preview["runtime"], "2 س 49 د")
        actor = self.client.get(reverse("actor_detail", args=[self.actor.pk]))
        self.assertContains(actor, "ليوناردو دي كابريو")
        self.movie.refresh_from_db()
        self.actor.refresh_from_db()
        self.assertEqual(self.movie.title, "Interstellar")
        self.assertEqual(self.movie.description, "Original English description.")
        self.assertEqual(self.actor.bio, "Original English biography.")

    def test_search_accepts_arabic_aliases_and_english_names_in_either_language(self):
        for language in ("en", "ar"):
            self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = language
            for query in ("بَيْن النُّجُوم", "Interstellar"):
                results = self.client.get(reverse("search_suggestions"), {"q": query}).json()["results"]
                self.assertEqual(len(results), 1)
                self.assertEqual(results[0]["original_title"], "Interstellar")
                full = self.client.get(reverse("movie_list"), {"q": query})
                self.assertEqual(list(full.context["movies"]), [self.movie])
            actor = self.client.get(reverse("actor_list"), {"q": "ليوناردو"})
            self.assertEqual(list(actor.context["actors"]), [self.actor])

    def test_arabic_forms_validation_and_csrf_protected_switch(self):
        self.arabic()
        response = self.client.get(reverse("movie_edit", args=[self.movie.pk]))
        self.assertEqual(response.context["form"].fields["title"].label, "اسم الفيلم")
        self.assertEqual(response.context["form"].fields["runtime_minutes"].label, "المدة بالدقائق")
        choices = dict(response.context["form"].fields["category"].choices)
        self.assertEqual(choices["Science Fiction"], "خيال علمي")
        response = self.client.post(reverse("movie_detail", args=[self.movie.pk]), {"score": "", "text": ""})
        self.assertTrue(response.context["form"].errors)
        self.assertContains(response, "هذا الحقل مطلوب.")
        self.assertEqual(response.context["form"].fields["text"].label, "رأيك")
        guarded = Client(enforce_csrf_checks=True)
        self.assertEqual(guarded.post(reverse("set_language"), {"language": "ar"}).status_code, 403)
        response = self.client.post(reverse("set_language"), {"language": "ar", "next": "https://example.org/"})
        self.assertEqual(response["Location"], "/")

    def test_all_template_messages_have_arabic_translations(self):
        for path in (settings.BASE_DIR / "templates").rglob("*.html"):
            for literal in re.findall(r"{% tr (\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*') %}", path.read_text(encoding="utf-8")):
                self.assertIn(ast.literal_eval(literal), UI, msg=str(path))
        self.assertEqual(len(CONTENT["movies"]), 24)
        self.assertEqual(len(CONTENT["actors"]), 45)
        with override("ar"):
            self.assertEqual(text("Watch later"), "أشاهد لاحقًا")
            self.assertEqual(text("{title} added to watch later.", title="كوكو"), "أُضيف كوكو إلى قائمة المشاهدة لاحقًا.")

    def test_new_catalog_entries_fall_back_to_their_original_text(self):
        with override("ar"):
            custom = Movie(title="My new film", description="A new description")
            self.assertEqual(custom.display_title, "My new film")
            self.assertEqual(custom.display_description, "A new description")
