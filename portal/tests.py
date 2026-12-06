import base64
import json
from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Category, ClaimRequest, LostFoundItem


class AuthenticationTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(
            username='student1',
            password='student123',
            email='student1@ua.edu.ph',
        )

    def test_login_page_renders_required_elements_and_styles(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        for token in [
            'id="id_username"',
            'id="id_password"',
            'id="btn-login"',
            'admin123',
            'student123',
            '@keyframes fadeUp',
            '.portal-card',
            'UA ASSUMPTIONFIND',
            'C-PEITEL2B',
        ]:
            self.assertIn(token, html)

    def test_register_page_renders_required_elements(self):
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        for token in ['id="id_username"', 'id="btn-register"', 'admin123', 'student123']:
            self.assertIn(token, html)

    def test_invalid_login_shows_error_alert(self):
        response = self.client.post(
            reverse('login'),
            {'username': 'student1', 'password': 'wrongpassword'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'alert-danger')

    def test_valid_login_and_logout_flow(self):
        response = self.client.post(
            reverse('login'),
            {'username': 'student1', 'password': 'student123'},
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="btn-logout"')
        self.assertContains(response, 'id="nav-create-item"')
        self.assertContains(response, 'student1')
        self.assertContains(response, 'alert-success')

        logout_response = self.client.post(reverse('logout'), follow=True)
        self.assertEqual(logout_response.status_code, 200)
        self.assertRedirects(logout_response, reverse('login'))
        self.assertContains(logout_response, 'You have been signed out.')

    def test_register_creates_user_and_redirects_to_login(self):
        response = self.client.post(
            reverse('register'),
            {
                'username': 'newstudent',
                'first_name': 'Maria',
                'last_name': 'Santos',
                'email': 'msantos@ua.edu.ph',
                'password1': 'UaPortal2026!',
                'password2': 'UaPortal2026!',
            },
            follow=True,
        )
        self.assertRedirects(response, reverse('login'))
        self.assertTrue(User.objects.filter(username='newstudent').exists())
        self.assertContains(response, 'alert-success')


class PortalCrudAndClaimsTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username='admin',
            password='admin123',
            is_staff=True,
            is_superuser=True,
        )
        self.owner = User.objects.create_user(
            username='student1',
            password='student123',
        )
        self.other_student = User.objects.create_user(
            username='student2',
            password='student123',
        )
        self.electronics = Category.objects.create(name='Electronics')
        self.wallets = Category.objects.create(name='Bags & Wallets')

        self.item = LostFoundItem.objects.create(
            title='White Wireless Earbuds',
            category=self.electronics,
            report_type=LostFoundItem.REPORT_TYPE_FOUND,
            status=LostFoundItem.STATUS_UNCLAIMED,
            location='UA Library',
            date_reported=timezone.localdate(),
            description='Found on the second floor reading table near the window.',
            verification_hint='Describe the sticker on the charging case.',
            reported_by=self.owner,
        )

    def test_protected_views_require_login(self):
        for url in [
            reverse('dashboard'),
            reverse('item_list'),
            reverse('item_create'),
            reverse('item_detail', args=[self.item.pk]),
            reverse('item_update', args=[self.item.pk]),
            reverse('item_delete', args=[self.item.pk]),
        ]:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)
            self.assertIn('/login/', response['Location'])

    def test_dashboard_kpi_counts(self):
        self.client.force_login(self.owner)
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_items'], 1)
        self.assertEqual(response.context['unclaimed_items'], 1)
        self.assertEqual(response.context['pending_claims'], 0)
        self.assertEqual(response.context['returned_items'], 0)
        self.assertContains(response, 'id="nav-create-item"')

    def test_item_list_search_and_filters(self):
        LostFoundItem.objects.create(
            title='Black Leather Wallet',
            category=self.wallets,
            report_type=LostFoundItem.REPORT_TYPE_LOST,
            status=LostFoundItem.STATUS_RETURNED,
            location='Main Canteen',
            date_reported=timezone.localdate(),
            description='Lost near the lunch counter at noon.',
            verification_hint='Name two cards inside the wallet.',
            reported_by=self.admin,
        )
        self.client.force_login(self.owner)

        r = self.client.get(reverse('item_list'), {'q': 'Wallet'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.context['items']), 1)
        self.assertContains(r, 'Black Leather Wallet')

        r = self.client.get(
            reverse('item_list'),
            {
                'category': self.electronics.pk,
                'report_type': 'FOUND',
                'status': 'UNCLAIMED',
            },
        )
        self.assertEqual(len(r.context['items']), 1)
        self.assertContains(r, 'White Wireless Earbuds')

    def test_item_create_and_validation(self):
        self.client.force_login(self.owner)
        get_resp = self.client.get(reverse('item_create'))
        self.assertEqual(get_resp.status_code, 200)
        self.assertContains(get_resp, 'id="btn-save-item"')

        # Future date rejected
        bad_resp = self.client.post(
            reverse('item_create'),
            {
                'title': 'Blue Tumbler',
                'category': self.wallets.pk,
                'report_type': 'FOUND',
                'status': 'UNCLAIMED',
                'location': 'Building A',
                'date_reported': (timezone.localdate() + timedelta(days=2)).isoformat(),
                'description': 'Found in Room A-204 after afternoon class.',
                'verification_hint': 'Sticker color near base',
            },
        )
        self.assertEqual(bad_resp.status_code, 200)
        self.assertContains(bad_resp, 'Date reported cannot be in the future.')

        # Valid create
        ok_resp = self.client.post(
            reverse('item_create'),
            {
                'title': 'Blue Insulated Tumbler',
                'category': self.wallets.pk,
                'report_type': 'FOUND',
                'status': 'UNCLAIMED',
                'location': 'Building A',
                'date_reported': timezone.localdate().isoformat(),
                'description': 'Found in Room A-204 after afternoon class.',
                'verification_hint': 'Sticker color near base',
            },
            follow=True,
        )
        new_item = LostFoundItem.objects.get(title='Blue Insulated Tumbler')
        self.assertEqual(new_item.reported_by, self.owner)
        self.assertTrue(new_item.tracking_code.startswith('UA-LF-'))
        self.assertRedirects(ok_resp, reverse('item_detail', args=[new_item.pk]))
        self.assertContains(ok_resp, 'id="item-qrcode"')
        self.assertContains(ok_resp, 'qrcode.min.js')

    def test_item_update_permissions_and_save(self):
        # Unauthorized student blocked
        self.client.force_login(self.other_student)
        blocked = self.client.get(reverse('item_update', args=[self.item.pk]), follow=True)
        self.assertRedirects(blocked, reverse('item_detail', args=[self.item.pk]))
        self.assertContains(blocked, 'You do not have permission to edit this item.')
        self.assertNotContains(blocked, 'id="btn-edit-item"')

        # Owner can update
        self.client.force_login(self.owner)
        detail = self.client.get(reverse('item_detail', args=[self.item.pk]))
        self.assertContains(detail, 'id="btn-edit-item"')
        self.assertContains(detail, 'id="btn-delete-item"')

        updated = self.client.post(
            reverse('item_update', args=[self.item.pk]),
            {
                'title': 'White Wireless Earbuds (Updated)',
                'category': self.electronics.pk,
                'report_type': 'FOUND',
                'status': 'UNCLAIMED',
                'location': 'UA Library 2F',
                'date_reported': timezone.localdate().isoformat(),
                'description': 'Found on the second floor reading table near the window.',
                'verification_hint': 'Describe the sticker on the charging case.',
            },
            follow=True,
        )
        self.assertRedirects(updated, reverse('item_detail', args=[self.item.pk]))
        self.item.refresh_from_db()
        self.assertEqual(self.item.title, 'White Wireless Earbuds (Updated)')
        self.assertEqual(self.item.location, 'UA Library 2F')

    def test_item_delete_permissions_and_confirmation(self):
        self.client.force_login(self.other_student)
        blocked = self.client.post(reverse('item_delete', args=[self.item.pk]), follow=True)
        self.assertRedirects(blocked, reverse('item_detail', args=[self.item.pk]))
        self.assertContains(blocked, 'You do not have permission to delete this item.')
        self.assertTrue(LostFoundItem.objects.filter(pk=self.item.pk).exists())

        self.client.force_login(self.admin)
        confirm = self.client.get(reverse('item_delete', args=[self.item.pk]))
        self.assertEqual(confirm.status_code, 200)
        self.assertContains(confirm, 'id="btn-confirm-delete"')

        deleted = self.client.post(reverse('item_delete', args=[self.item.pk]), follow=True)
        self.assertRedirects(deleted, reverse('item_list'))
        self.assertFalse(LostFoundItem.objects.filter(pk=self.item.pk).exists())

    def test_claim_submission_and_approval_marks_item_returned(self):
        # Other student submits claim
        self.client.force_login(self.other_student)
        claim_resp = self.client.post(
            reverse('item_detail', args=[self.item.pk]),
            {'proof_description': 'It has a blue university crest sticker on the back of the case.'},
            follow=True,
        )
        self.assertRedirects(claim_resp, reverse('item_detail', args=[self.item.pk]))
        claim = ClaimRequest.objects.get(item=self.item, claimant=self.other_student)
        self.assertTrue(claim.claim_code.startswith('CLM-'))
        self.item.refresh_from_db()
        self.assertEqual(self.item.status, LostFoundItem.STATUS_PENDING)

        # Claimant cannot self-approve
        unauth = self.client.post(
            reverse('claim_update_status', args=[claim.pk]),
            {'status': 'APPROVED'},
            follow=True,
        )
        self.assertContains(unauth, 'You do not have permission to update this claim.')
        claim.refresh_from_db()
        self.assertEqual(claim.status, ClaimRequest.STATUS_PENDING)

        # Staff approves -> parent item becomes RETURNED and Claim Pass QR renders
        self.client.force_login(self.admin)
        approve = self.client.post(
            reverse('claim_update_status', args=[claim.pk]),
            {'status': 'APPROVED'},
            follow=True,
        )
        self.assertRedirects(approve, reverse('item_detail', args=[self.item.pk]))
        claim.refresh_from_db()
        self.item.refresh_from_db()
        self.assertEqual(claim.status, ClaimRequest.STATUS_APPROVED)
        self.assertEqual(self.item.status, LostFoundItem.STATUS_RETURNED)
        self.assertContains(approve, 'id="claim-qrcode"')
        self.assertContains(approve, claim.claim_code)

    def test_claim_rejection_reverts_item_to_unclaimed(self):
        claim = ClaimRequest.objects.create(
            item=self.item,
            claimant=self.other_student,
            proof_description='I think this might be my white earbuds case.',
        )
        self.item.status = LostFoundItem.STATUS_PENDING
        self.item.save()

        self.client.force_login(self.owner)
        resp = self.client.post(
            reverse('claim_update_status', args=[claim.pk]),
            {'status': 'REJECTED'},
            follow=True,
        )
        self.assertRedirects(resp, reverse('item_detail', args=[self.item.pk]))
        claim.refresh_from_db()
        self.item.refresh_from_db()
        self.assertEqual(claim.status, ClaimRequest.STATUS_REJECTED)
        self.assertEqual(self.item.status, LostFoundItem.STATUS_UNCLAIMED)


class RestApiTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username='admin',
            password='admin123',
            is_staff=True,
            is_superuser=True,
        )
        self.owner = User.objects.create_user(
            username='student1',
            password='student123',
        )
        self.other = User.objects.create_user(
            username='student2',
            password='student123',
        )
        self.category = Category.objects.create(name='Electronics')
        self.item = LostFoundItem.objects.create(
            title='Silver Power Bank',
            category=self.category,
            report_type=LostFoundItem.REPORT_TYPE_FOUND,
            status=LostFoundItem.STATUS_UNCLAIMED,
            location='UA Library',
            date_reported=timezone.localdate(),
            description='Found near the charging station on the ground floor.',
            verification_hint='State the brand and sticker on the back.',
            reported_by=self.owner,
        )

    def _basic_auth_header(self, username, password):
        token = base64.b64encode(f'{username}:{password}'.encode('utf-8')).decode('ascii')
        return f'Basic {token}'

    def test_api_items_get_and_filters(self):
        LostFoundItem.objects.create(
            title='Blue Umbrella',
            category=self.category,
            report_type=LostFoundItem.REPORT_TYPE_LOST,
            status=LostFoundItem.STATUS_RETURNED,
            location='Main Canteen',
            date_reported=timezone.localdate(),
            description='Left beside the entrance table.',
            verification_hint='Handle color',
            reported_by=self.admin,
        )

        resp = self.client.get(reverse('api_items'))
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data['count'], 2)
        self.assertEqual(len(data['items']), 2)

        q_resp = self.client.get(reverse('api_items'), {'q': 'Power Bank', 'status': 'UNCLAIMED'})
        self.assertEqual(q_resp.status_code, 200)
        q_data = q_resp.json()
        self.assertEqual(q_data['count'], 1)
        self.assertEqual(q_data['items'][0]['tracking_code'], self.item.tracking_code)

    def test_api_items_post_unauthenticated_returns_401(self):
        resp = self.client.post(
            reverse('api_items'),
            data=json.dumps({'title': 'Test'}),
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 401)

    def test_api_items_post_basic_auth_validation_and_201(self):
        headers = {'HTTP_AUTHORIZATION': self._basic_auth_header('student1', 'student123')}

        # Missing required fields -> 400
        bad_resp = self.client.post(
            reverse('api_items'),
            data=json.dumps({'title': 'Incomplete Item'}),
            content_type='application/json',
            **headers,
        )
        self.assertEqual(bad_resp.status_code, 400)
        self.assertIn('errors', bad_resp.json())

        # Valid payload -> 201
        valid_payload = {
            'title': 'Black Calculator',
            'category_id': self.category.pk,
            'report_type': 'FOUND',
            'location': 'Building A',
            'date_reported': timezone.localdate().isoformat(),
            'description': 'Found on desk in Room A-102.',
        }
        ok_resp = self.client.post(
            reverse('api_items'),
            data=json.dumps(valid_payload),
            content_type='application/json',
            **headers,
        )
        self.assertEqual(ok_resp.status_code, 201)
        body = ok_resp.json()
        self.assertEqual(body['title'], 'Black Calculator')
        self.assertEqual(body['reported_by'], 'student1')
        self.assertTrue(body['tracking_code'].startswith('UA-LF-'))

    def test_api_item_detail_get_404_and_200(self):
        missing = self.client.get(reverse('api_item_detail', args=[99999]))
        self.assertEqual(missing.status_code, 404)

        ok = self.client.get(reverse('api_item_detail', args=[self.item.pk]))
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.json()['tracking_code'], self.item.tracking_code)

    def test_api_item_detail_patch_auth_and_update(self):
        # Unauthenticated -> 401
        unauth = self.client.patch(
            reverse('api_item_detail', args=[self.item.pk]),
            data=json.dumps({'status': 'RETURNED'}),
            content_type='application/json',
        )
        self.assertEqual(unauth.status_code, 401)

        # Invalid status -> 400
        self.client.force_login(self.owner)
        bad = self.client.patch(
            reverse('api_item_detail', args=[self.item.pk]),
            data=json.dumps({'status': 'INVALID_STATUS'}),
            content_type='application/json',
        )
        self.assertEqual(bad.status_code, 400)

        # Valid PATCH -> 200
        ok = self.client.patch(
            reverse('api_item_detail', args=[self.item.pk]),
            data=json.dumps({'status': 'RETURNED'}),
            content_type='application/json',
        )
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.json()['status'], 'RETURNED')
        self.item.refresh_from_db()
        self.assertEqual(self.item.status, LostFoundItem.STATUS_RETURNED)

    def test_api_item_detail_delete_auth_401_403_200(self):
        # Unauthenticated -> 401
        r401 = self.client.delete(reverse('api_item_detail', args=[self.item.pk]))
        self.assertEqual(r401.status_code, 401)

        # Forbidden user -> 403
        r403 = self.client.delete(
            reverse('api_item_detail', args=[self.item.pk]),
            HTTP_AUTHORIZATION=self._basic_auth_header('student2', 'student123'),
        )
        self.assertEqual(r403.status_code, 403)
        self.assertTrue(LostFoundItem.objects.filter(pk=self.item.pk).exists())

        # Staff user -> 200
        r200 = self.client.delete(
            reverse('api_item_detail', args=[self.item.pk]),
            HTTP_AUTHORIZATION=self._basic_auth_header('admin', 'admin123'),
        )
        self.assertEqual(r200.status_code, 200)
        self.assertEqual(r200.json(), {'message': 'Item deleted'})
        self.assertFalse(LostFoundItem.objects.filter(pk=self.item.pk).exists())

    def test_item_list_template_includes_fetch_api_and_mark_returned(self):
        self.client.force_login(self.owner)
        resp = self.client.get(reverse('item_list'))
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode()
        self.assertIn('/api/items/', html)
        self.assertIn('X-CSRFToken', html)
        self.assertIn('btn-mark-returned', html)
        self.assertIn('Mark Returned', html)
