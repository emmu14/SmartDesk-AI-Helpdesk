
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Notification
from django.conf import settings
from django.test import override_settings

User = get_user_model()


@override_settings(
    STORAGES={
        **settings.STORAGES,
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        },
    }
)
class NotificationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testemployee',
            password='testpass123',
            role='employee'
        )

        self.notification = Notification.objects.create(
            recipient=self.user,
            message='Your ticket has been updated.'
        )

    def test_notification_list_requires_login(self):
        response = self.client.get(reverse('notifications:list'))

        self.assertEqual(response.status_code, 302)


    def test_unread_count_requires_login(self):
            response = self.client.get(
                reverse('notifications:unread_count')
            )

            self.assertEqual(response.status_code, 302)


    def test_user_can_view_own_notifications(self):
        self.client.login(
            username='testemployee',
            password='testpass123'
        )

        response = self.client.get(reverse('notifications:list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            'Your ticket has been updated.'
        )

    def test_unread_notification_count(self):
        self.client.login(
            username='testemployee',
            password='testpass123'
        )

        response = self.client.get(
            reverse('notifications:unread_count')
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['unread_count'], 1)

    def test_user_can_mark_notification_as_read(self):
        self.client.login(
            username='testemployee',
            password='testpass123'
        )

        response = self.client.post(
            reverse(
                'notifications:mark_as_read',
                args=[self.notification.id]
            )
        )

        self.assertEqual(response.status_code, 302)

        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)



    def test_mark_notification_as_read_rejects_get_request(self):
        self.client.login(
            username='testemployee',
            password='testpass123'
        )

        response = self.client.get(
            reverse(
                'notifications:mark_as_read',
                args=[self.notification.id]
            )
        )

        self.assertEqual(response.status_code, 405)

        self.notification.refresh_from_db()
        self.assertFalse(self.notification.is_read)



    def test_user_cannot_mark_another_users_notification_as_read(self):
        other_user = User.objects.create_user(
            username='anotheremployee',
            password='testpass123',
            role='employee'
        )

        other_notification = Notification.objects.create(
            recipient=other_user,
            message='This belongs to another employee.'
        )

        self.client.login(
            username='testemployee',
            password='testpass123'
        )

        response = self.client.post(
            reverse(
                'notifications:mark_as_read',
                args=[other_notification.id]
            )
        )

        self.assertEqual(response.status_code, 404)

        other_notification.refresh_from_db()
        self.assertFalse(other_notification.is_read)

    def test_user_can_mark_all_own_notifications_as_read(self):
        Notification.objects.create(
            recipient=self.user,
            message='Second notification.'
        )

        self.client.login(
            username='testemployee',
            password='testpass123'
        )

        response = self.client.post(
            reverse('notifications:mark_all_as_read')
        )

        self.assertEqual(response.status_code, 302)

        unread_count = Notification.objects.filter(
            recipient=self.user,
            is_read=False
        ).count()

        self.assertEqual(unread_count, 0)


    def test_latest_notifications_api(self):
        self.client.login(
            username='testemployee',
            password='testpass123'
        )

        response = self.client.get(
            reverse('notifications:latest')
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertIn('notifications', data)
        self.assertEqual(len(data['notifications']), 1)

        self.assertEqual(
            data['notifications'][0]['message'],
            'Your ticket has been updated.'
        )



    def test_unread_count_only_shows_own_notifications(self):
        other_user = User.objects.create_user(
            username='anotheremployee',
            password='testpass123',
            role='employee'
        )

        Notification.objects.create(
            recipient=other_user,
            message='Private notification.'
        )

        self.client.login(
            username='testemployee',
            password='testpass123'
        )

        response = self.client.get(
            reverse('notifications:unread_count')
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['unread_count'], 1)

    def test_latest_notifications_only_shows_own_notifications(self):
        other_user = User.objects.create_user(
            username='anotheremployee',
            password='testpass123',
            role='employee'
        )

        Notification.objects.create(
            recipient=other_user,
            message='Private notification.'
        )

        self.client.login(
            username='testemployee',
            password='testpass123'
        )

        response = self.client.get(
            reverse('notifications:latest')
        )

        self.assertEqual(response.status_code, 200)

        messages = [
            notification['message']
            for notification in response.json()['notifications']
        ]

        self.assertIn(
            'Your ticket has been updated.',
            messages
        )

        self.assertNotIn(
            'Private notification.',
            messages
        )

    def test_mark_all_as_read_does_not_affect_other_users(self):
        other_user = User.objects.create_user(
            username='anotheremployee',
            password='testpass123',
            role='employee'
        )

        other_notification = Notification.objects.create(
            recipient=other_user,
            message='Private notification.'
        )

        self.client.login(
            username='testemployee',
            password='testpass123'
        )

        response = self.client.post(
            reverse('notifications:mark_all_as_read')
        )

        self.assertEqual(response.status_code, 302)

        other_notification.refresh_from_db()

        self.assertFalse(other_notification.is_read)


    def test_latest_notifications_returns_maximum_five(self):
        for number in range(6):
            Notification.objects.create(
                recipient=self.user,
                message=f'Notification {number}'
            )

        self.client.login(
            username='testemployee',
            password='testpass123'
        )

        response = self.client.get(
            reverse('notifications:latest')
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            len(response.json()['notifications']),
            5
        )
