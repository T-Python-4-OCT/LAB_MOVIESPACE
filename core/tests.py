from urllib.parse import parse_qs, urlsplit
from bs4 import BeautifulSoup
from io import BytesIO
from pathlib import Path
import tempfile
from PIL import Image
from django.apps import apps
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.db.models import CharField, TextField, PositiveSmallIntegerField, ImageField, ManyToManyField, ForeignKey, DateTimeField
from django.test import TestCase, Client, override_settings
from django.urls import reverse, resolve
from actors.models import Actor
from movies.models import Movie, MovieImage, Review


def upload(name='test.png', color='orange'):
    stream=BytesIO()
    Image.new('RGB', (60, 90), color).save(stream, 'PNG')
    return SimpleUploadedFile(name, stream.getvalue(), content_type='image/png')


class AcceptanceTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.media=tempfile.TemporaryDirectory()
        cls.override=override_settings(MEDIA_ROOT=cls.media.name)
        cls.override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls.override.disable()
        cls.media.cleanup()

    @classmethod
    def setUpTestData(cls):
        cls.editor = get_user_model().objects.create_superuser('catalogue-editor')

    def setUp(self):
        self.actor=Actor.objects.create(name='Shared Actor',bio='A real biography.',avatar=upload())
        self.movie=Movie.objects.create(title='Night Story',description='A story.',release_year=2024,category='Horror',age_rating='R15',featured_image=upload())
        self.other=Movie.objects.create(title='Another Night',description='Another story.',release_year=2014,category='Drama',age_rating='PG',featured_image=upload())
        self.movie.cast.add(self.actor)
        self.other.cast.add(self.actor)

    def movie_payload(self, **changes):
        data={'title':'New Film','description':'New description','release_year':2020,'category':'Comedy','age_rating':'PG','cast':[self.actor.pk]}
        data.update(changes)
        return data

    def test_exact_first_party_apps_models_and_relationships(self):
        self.assertEqual([a.label for a in apps.get_app_configs() if not a.name.startswith('django.')], ['core','movies','actors'])
        specs={Movie:{'title':CharField,'description':TextField,'release_year':PositiveSmallIntegerField,'category':CharField,'age_rating':CharField,'cast':ManyToManyField,'featured_image':ImageField},Actor:{'name':CharField,'bio':TextField,'avatar':ImageField},Review:{'movie':ForeignKey,'text':TextField,'score':PositiveSmallIntegerField,'created_at':DateTimeField},MovieImage:{'movie':ForeignKey,'image':ImageField}}
        for model,fields in specs.items():
            for name,kind in fields.items():
                self.assertIsInstance(model._meta.get_field(name),kind)
        self.assertEqual(Review._meta.get_field('score').choices,[(n,str(n)) for n in range(1,6)])
        self.assertTrue(Review._meta.get_field('created_at').auto_now_add)

    def test_all_eleven_pages_share_navigation_footer_and_fbvs(self):
        self.client.force_login(self.editor)
        urls=[reverse('core:home'),reverse('movies:list'),self.movie.get_absolute_url(),reverse('movies:add'),reverse('movies:edit',args=[self.movie.pk]),reverse('movies:delete',args=[self.movie.pk]),reverse('actors:list'),self.actor.get_absolute_url(),reverse('actors:add'),reverse('actors:edit',args=[self.actor.pk]),reverse('actors:delete',args=[self.actor.pk])]
        for url in urls:
            with self.subTest(url=url):
                response=self.client.get(url)
                self.assertEqual(response.status_code,200)
                self.assertContains(response,'aria-label="Main navigation"')
                self.assertContains(response,'site-footer')
                self.assertTemplateUsed(response,'base.html')
                self.assertFalse(hasattr(resolve(url).func,'view_class'))

    def test_search_filters_individually_together_and_reset(self):
        for params,count in [({'q':'nIGht'},2),({'category':'Horror'},1),({'age_rating':'PG'},1),({'q':'nIGht','category':'Horror','age_rating':'R15'},1),({},2)]:
            response=self.client.get(reverse('movies:list'),params)
            self.assertEqual(len(response.context['movies']),count)
        response=self.client.get(reverse('movies:list'),{'q':'nIGht','category':'Horror','age_rating':'R15'})
        self.assertContains(response,'value="nIGht"')
        self.assertContains(response,'value="Horror" checked')
        self.assertContains(response,'value="R15" selected')
        self.assertContains(response,f'href="{reverse("movies:list")}">Reset')
        self.assertContains(self.client.get(reverse('movies:list'),{'q':'missing'}),'No movies found for “missing”.')
        response=self.client.get(reverse('actors:list'),{'q':'sHaReD'})
        self.assertEqual(list(response.context['actors']),[self.actor])
        self.assertContains(self.client.get(reverse('actors:list'),{'q':'missing'}),'No actors match your search.')

    def test_filtered_pagination_keeps_all_categories_and_search(self):
        for i in range(8):
            Movie.objects.create(title=f'Night {i}', release_year=2024, category='Action' if i % 2 else 'Horror',
                                 age_rating='PG', featured_image='poster.png')
            Actor.objects.create(name=f'Guest {i}', bio='Bio', avatar='portrait.png')
        cases = [
            ('movies', {'q': 'night', 'category': ['Horror', 'Action'], 'age_rating': 'PG'}, '.movie-card'),
            ('actors', {'q': 'guest'}, '.actor-card'),
        ]
        for name, filters, selector in cases:
            with self.subTest(name=name):
                url = reverse(f'{name}:list')
                first = self.client.get(url, filters)
                html = BeautifulSoup(first.content, 'html.parser')
                self.assertEqual(len(html.select(selector)), 6)
                self.assertEqual(html.select_one('.archive-count').text, '08')
                next_url = html.select_one('a[rel=next]')['href']
                expected = {k: v if isinstance(v, list) else [v] for k, v in filters.items()}
                self.assertEqual(parse_qs(urlsplit(next_url).query), {**expected, 'page': ['2']})
                second = self.client.get(url + next_url)
                self.assertEqual(len(second.context[name]), 2)
                self.assertFalse(set(first.context[name]) & set(second.context[name]))
                self.assertContains(second, 'rel="prev"')
                self.assertNotContains(second, 'rel="next"')
                if name == 'movies':
                    self.assertEqual({m.category for m in first.context[name]}, {'Horror', 'Action'})

    def test_average_on_details_and_all_movie_cards(self):
        Review.objects.create(movie=self.movie, text='First', score=3)
        Review.objects.create(movie=self.movie, text='Second', score=4)
        self.assertContains(self.client.get(self.movie.get_absolute_url()), 'Average rating ★ 3.5/5')
        for url in [reverse('movies:list'), reverse('core:home'), self.actor.get_absolute_url()]:
            html = BeautifulSoup(self.client.get(url).content, 'html.parser')
            ratings = {card.h3.get_text(strip=True): card.select_one('.rating-pill').text
                       for card in html.select('.movie-card')}
            self.assertEqual(ratings[self.movie.title], '★ 3.5/5')
            self.assertEqual(ratings[self.other.title], 'Not yet rated')

    def test_success_messages_follow_each_write_once(self):
        self.client.force_login(self.editor)
        def submit(url, data, expected):
            response = self.client.post(url, data, follow=True)
            html = BeautifulSoup(response.content, 'html.parser')
            self.assertEqual(html.select_one('[role=status]').get_text(strip=True), expected)
            self.assertNotContains(self.client.get(response.redirect_chain[-1][0]), 'class="feedback"')

        submit(reverse('movies:add'), self.movie_payload(featured_image=upload()), 'Added New Film.')
        movie = Movie.objects.get(title='New Film')
        edit = reverse('movies:edit', args=[movie.pk])
        submit(edit, self.movie_payload(title='Edited'), 'Updated Edited.')
        submit(movie.get_absolute_url(), {'text': 'Review', 'score': '5'}, 'Your review was published.')
        submit(edit, {'action': 'gallery_add', 'image': upload()}, 'Gallery image added.')
        submit(reverse('movies:gallery_delete', args=[movie.pk, movie.images.get().pk]), {}, 'Gallery image removed.')
        submit(reverse('movies:delete', args=[movie.pk]), {}, 'Deleted Edited.')
        submit(reverse('actors:add'), {'name': 'Guest', 'bio': 'Bio', 'avatar': upload()}, 'Added Guest.')
        actor = Actor.objects.get(name='Guest')
        submit(reverse('actors:edit', args=[actor.pk]), {'name': 'New Guest', 'bio': 'Bio'}, 'Updated New Guest.')
        submit(reverse('actors:delete', args=[actor.pk]), {}, 'Deleted New Guest.')

    def test_cast_navigation_and_home_rankings(self):
        self.assertContains(self.client.get(self.movie.get_absolute_url()),self.actor.get_absolute_url())
        response=self.client.get(self.actor.get_absolute_url())
        self.assertContains(response,self.other.get_absolute_url())
        low=Actor.objects.create(name='A solo actor',bio='Bio',avatar=upload())
        self.movie.cast.add(low)
        response=self.client.get(reverse('core:home'))
        self.assertEqual(response.context['actors'][0],self.actor)
        self.assertEqual(response.context['movies'][0],self.movie)

    def test_review_publication_order_and_integer_validation(self):
        self.client.force_login(self.editor)
        old=Review.objects.create(movie=self.movie,text='Old review',score=2)
        response=self.client.post(self.movie.get_absolute_url(),{'text':'Fresh perspective','score':5})
        self.assertRedirects(response,self.movie.get_absolute_url()+f'#review-{self.movie.reviews.first().pk}')
        self.assertEqual(self.movie.reviews.first().text,'Fresh perspective')
        self.assertFalse(self.other.reviews.exists())
        self.assertContains(self.client.get(self.movie.get_absolute_url()),'Fresh perspective')
        home=self.client.get(reverse('core:home'))
        self.assertEqual(home.context['reviews'][0].text,'Fresh perspective')
        for score in ['0','6','4.5','abc','-1']:
            response=self.client.post(self.movie.get_absolute_url(),{'text':'Invalid','score':score})
            self.assertTrue(response.context['form'].errors)
        self.assertEqual(self.movie.reviews.count(),2)
        with self.assertRaises(IntegrityError),transaction.atomic():
            Review.objects.create(movie=self.movie,text='Invalid database score',score=6)

    def test_create_edit_replace_movie_and_cast(self):
        self.client.force_login(self.editor)
        response=self.client.post(reverse('movies:add'),self.movie_payload(featured_image=upload('new.png')))
        movie=Movie.objects.get(title='New Film')
        self.assertRedirects(response,movie.get_absolute_url())
        self.assertEqual(list(movie.cast.all()),[self.actor])
        old_name=movie.featured_image.name
        response=self.client.post(reverse('movies:edit',args=[movie.pk]),self.movie_payload(title='Edited Film',featured_image=upload('replacement.png'),cast=[]))
        movie.refresh_from_db()
        self.assertEqual(movie.title,'Edited Film')
        self.assertFalse(movie.cast.exists())
        self.assertNotEqual(movie.featured_image.name,old_name)
        self.assertTrue(Path(movie.featured_image.path).exists())
        response=self.client.post(reverse('movies:edit',args=[movie.pk]),self.movie_payload(title='Saved without upload'))
        self.assertEqual(response.status_code,302)
        response=self.client.post(reverse('movies:add'),self.movie_payload(featured_image=SimpleUploadedFile('fake.png',b'not an image',content_type='image/png')))
        self.assertIn('featured_image',response.context['form'].errors)
        response=self.client.post(reverse('movies:add'),self.movie_payload(release_year=-1))
        self.assertIn('release_year',response.context['form'].errors)
        self.assertIn('featured_image',response.context['form'].errors)

    def test_create_edit_replace_actor(self):
        self.client.force_login(self.editor)
        response=self.client.post(reverse('actors:add'),{'name':'New Actor','bio':'Biography','avatar':upload('actor.png')})
        actor=Actor.objects.get(name='New Actor')
        self.assertRedirects(response,actor.get_absolute_url())
        old=actor.avatar.name
        self.client.post(reverse('actors:edit',args=[actor.pk]),{'name':'Edited Actor','bio':'New biography','avatar':upload('replacement-actor.png')})
        actor.refresh_from_db()
        self.assertEqual(actor.name,'Edited Actor')
        self.assertNotEqual(actor.avatar.name,old)
        self.assertTrue(Path(actor.avatar.path).exists())
        response=self.client.post(reverse('actors:edit',args=[actor.pk]),{'name':'Kept portrait','bio':'Biography'})
        self.assertEqual(response.status_code,302)
        response=self.client.post(reverse('actors:add'),{'name':'Bad','bio':'Bio','avatar':SimpleUploadedFile('bad.jpg',b'invalid')})
        self.assertIn('avatar',response.context['form'].errors)

    def test_two_gallery_uploads_remove_one_and_ownership(self):
        self.client.force_login(self.editor)
        edit=reverse('movies:edit',args=[self.movie.pk])
        for name in ['frame1.png','frame2.png']:
            self.assertEqual(self.client.post(edit,{'action':'gallery_add','image':upload(name)}).status_code,302)
        self.assertEqual(self.movie.images.count(),2)
        for image in self.movie.images.all():
            self.assertContains(self.client.get(self.movie.get_absolute_url()),image.image.url)
        first=self.movie.images.first()
        foreign=reverse('movies:gallery_delete',args=[self.other.pk,first.pk])
        self.assertEqual(self.client.post(foreign).status_code,404)
        url=reverse('movies:gallery_delete',args=[self.movie.pk,first.pk])
        self.assertEqual(self.client.get(url).status_code,405)
        self.client.post(url)
        self.assertEqual(self.movie.images.count(),1)
        self.assertNotContains(self.client.get(self.movie.get_absolute_url()),first.image.url)
        for name in ['third.png','fourth.png','fifth.png','sixth.png']:
            self.client.post(edit,{'action':'gallery_add','image':upload(name)})
        self.assertEqual(self.movie.images.count(),4)
        self.client.post(reverse('movies:gallery_delete',args=[self.movie.pk,self.movie.images.first().pk]))
        self.assertEqual(self.movie.images.count(),3)
        self.assertNotContains(self.client.get(self.movie.get_absolute_url()),first.image.url)
        response=self.client.post(edit,{'action':'gallery_add','image':SimpleUploadedFile('bad.png',b'bad')})
        self.assertTrue(response.context['gallery_form'].errors)

    def test_confirm_cancel_delete_and_cascades(self):
        self.client.force_login(self.editor)
        review=Review.objects.create(movie=self.movie,text='Review',score=4)
        image=MovieImage.objects.create(movie=self.movie,image=upload())
        url=reverse('movies:delete',args=[self.movie.pk])
        response=self.client.get(url)
        self.assertContains(response,self.movie.title)
        self.assertContains(response,f'href="{self.movie.get_absolute_url()}"')
        self.assertTrue(Movie.objects.filter(pk=self.movie.pk).exists())
        self.client.post(url)
        self.assertFalse(Review.objects.filter(pk=review.pk).exists())
        self.assertFalse(MovieImage.objects.filter(pk=image.pk).exists())
        self.assertTrue(Actor.objects.filter(pk=self.actor.pk).exists())
        url=reverse('actors:delete',args=[self.actor.pk])
        self.assertContains(self.client.get(url),self.actor.name)
        self.assertTrue(Actor.objects.filter(pk=self.actor.pk).exists())
        self.client.post(url)
        self.assertFalse(self.other.cast.exists())
        self.assertTrue(Movie.objects.filter(pk=self.other.pk).exists())

    def test_csrf_and_http_methods(self):
        self.client.force_login(self.editor)
        client=Client(enforce_csrf_checks=True)
        client.force_login(self.editor)
        for url in [reverse('movies:add'),reverse('actors:add'),self.movie.get_absolute_url(),reverse('movies:edit',args=[self.movie.pk]),reverse('actors:edit',args=[self.actor.pk]),reverse('movies:delete',args=[self.movie.pk]),reverse('actors:delete',args=[self.actor.pk])]:
            self.assertEqual(client.post(url,{}).status_code,403)
        response=client.get(self.movie.get_absolute_url())
        token=response.cookies['csrftoken'].value
        response=client.post(self.movie.get_absolute_url(),{'text':'With CSRF','score':3,'csrfmiddlewaretoken':token})
        self.assertEqual(response.status_code,302)
        self.assertEqual(self.client.post(reverse('core:home')).status_code,405)
        self.assertEqual(self.client.put(reverse('movies:delete',args=[self.movie.pk])).status_code,405)
        self.assertEqual(self.client.get('/movies/999999/').status_code,404)
        self.assertEqual(self.client.get('/actors/999999/').status_code,404)


class SeedTests(TestCase):
    def test_seed_catalogue_idempotent_local_images_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as directory,override_settings(MEDIA_ROOT=directory):
            call_command('seed_moviespace',verbosity=0)
            counts=(Movie.objects.count(),Actor.objects.count(),Review.objects.count(),MovieImage.objects.count())
            self.assertEqual(counts,(10,28,44,20))
            for title, rating in [('Sattar', 'PG12'), ('Hobal', 'PG15'), ('Mandoob (Night Courier)', 'R15')]:
                movie = Movie.objects.get(title=title)
                self.assertEqual(movie.age_rating, rating)
                self.assertEqual(movie.cast.count(), 4)
                self.assertEqual(movie.images.count(), 2)
                self.assertContains(self.client.get(movie.get_absolute_url()), f'images/ratings/{rating}.svg')
            film=Movie.objects.first()
            film.description='User edited description'
            film.save()
            call_command('seed_moviespace',verbosity=0)
            self.assertEqual(counts,(Movie.objects.count(),Actor.objects.count(),Review.objects.count(),MovieImage.objects.count()))
            film.refresh_from_db()
            self.assertEqual(film.description,'User edited description')
            for obj,field in [(m,'featured_image') for m in Movie.objects.all()]+[(a,'avatar') for a in Actor.objects.all()]+[(i,'image') for i in MovieImage.objects.all()]:
                image=getattr(obj,field)
                self.assertTrue(image.name.startswith('seed/'))
                self.assertTrue(Path(image.path).exists())
                self.assertTrue((settings.BASE_DIR/'static/images'/image.name.removeprefix('seed/')).exists())
