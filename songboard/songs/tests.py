from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from .models import Song


class PublicSubmitTests(TestCase):
    def test_submit_get_shows_form(self):
        resp = self.client.get(reverse('submit_song'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'name="title"', html=False)
        self.assertContains(resp, 'name="artist"', html=False)
        self.assertContains(resp, 'csrfmiddlewaretoken', html=False)

    def test_submit_post_saves_and_thanks(self):
        data = {"title": "Blue Monday", "artist": "New Order"}
        resp = self.client.post(reverse('submit_song'), data=data, follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, 'songs/thanks.html')
        self.assertIn('Blue Monday', resp.content.decode())
        self.assertIn('New Order', resp.content.decode())
        self.assertEqual(Song.objects.count(), 1)

    def test_submit_honeypot_skips_save(self):
        data = {"title": "Spam", "artist": "Bot", "website": "http://spam.test"}
        resp = self.client.post(reverse('submit_song'), data=data)
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, 'songs/thanks.html')
        self.assertEqual(Song.objects.count(), 0)


class ProtectedListTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="tester", password="secret123!"
        )

    def test_login_page_renders(self):
        resp = self.client.get('/accounts/login/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'name="username"', html=False)

    def test_list_requires_login(self):
        resp = self.client.get(reverse('song_list'))
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/accounts/login/', resp['Location'])

    def test_list_and_partial_authenticated(self):
        Song.objects.create(title="Song A", artist="Artist A")
        Song.objects.create(title="Song B", artist="Artist B")
        self.assertTrue(self.client.login(username="tester", password="secret123!"))

        page = self.client.get(reverse('song_list'))
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, 'hx-get="' + reverse('song_list_partial') + '"', html=False)

        partial = self.client.get(reverse('song_list_partial'))
        self.assertEqual(partial.status_code, 200)
        body = partial.content.decode()
        self.assertIn('Song A', body)
        self.assertIn('Artist A', body)
        self.assertIn('Song B', body)

    def test_polling_reflects_new_song(self):
        self.assertTrue(self.client.login(username="tester", password="secret123!"))
        first = self.client.get(reverse('song_list_partial')).content.decode()
        self.assertNotIn('Polly', first)
        Song.objects.create(title="Polly", artist="Nirvana")
        second = self.client.get(reverse('song_list_partial')).content.decode()
        self.assertIn('Polly', second)


class DeleteTests(TestCase):
    def setUp(self):
        self.staff_user = get_user_model().objects.create_user(
            username="staff", password="secret123!", is_staff=True
        )
        self.regular_user = get_user_model().objects.create_user(
            username="regular", password="secret123!"
        )

    def test_delete_requires_staff(self):
        song = Song.objects.create(title="One", artist="U2")
        self.assertTrue(self.client.login(username="regular", password="secret123!"))
        resp = self.client.post(reverse('song_delete', args=[song.id]))
        self.assertEqual(resp.status_code, 403)
        self.assertEqual(Song.objects.count(), 1)

    def test_staff_can_delete(self):
        song = Song.objects.create(title="One", artist="U2")
        self.assertTrue(self.client.login(username="staff", password="secret123!"))
        resp = self.client.post(
            reverse('song_delete', args=[song.id]),
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Song.objects.count(), 0)
