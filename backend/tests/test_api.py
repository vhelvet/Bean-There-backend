"""API tests for the Bean There backend.

Run with:  python manage.py test
"""
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from accounts.models import CustomUser
from cafe.models import Cafe

STRONG_PASSWORD = "Brew!ng2025"


def make_user(username="ana", email=None):
    return CustomUser.objects.create_user(
        username=username, email=email or f"{username}@example.com", password=STRONG_PASSWORD
    )


class AccountTests(APITestCase):
    def test_register_normalizes_philippine_phone_number(self):
        res = self.client.post("/accounts/register/", {
            "username": "ana", "email": "ana@example.com", "full_name": "Ana Cruz",
            "phone_number": "09171234567", "password": STRONG_PASSWORD, "confirm_password": STRONG_PASSWORD,
        })
        self.assertEqual(res.status_code, 201, res.data)
        user = CustomUser.objects.get(username="ana")
        self.assertEqual(user.phone_number, "+639171234567")
        self.assertEqual((user.first_name, user.last_name), ("Ana", "Cruz"))

    def test_register_rejects_weak_password(self):
        res = self.client.post("/accounts/register/", {
            "username": "ana", "email": "ana@example.com", "full_name": "Ana",
            "password": "password", "confirm_password": "password",
        })
        self.assertEqual(res.status_code, 400)

    def test_login_accepts_email_and_returns_token(self):
        make_user()
        res = self.client.post("/accounts/login/", {"username": "ana@example.com", "password": STRONG_PASSWORD})
        self.assertEqual(res.status_code, 200)
        self.assertIn("token", res.data)

    def test_login_rejects_wrong_password(self):
        make_user()
        res = self.client.post("/accounts/login/", {"username": "ana", "password": "Wrong!pass1"})
        self.assertEqual(res.status_code, 401)


class CafeTests(APITestCase):
    def setUp(self):
        Cafe.objects.create(name="Tinatangi Cafe", opening_hours="7AM - 12MN", services=["Wi-Fi", "Parking"])
        Cafe.objects.create(name="Early Bird", opening_hours="6AM - 2PM", services=["Takeout"])

    def test_list_is_public(self):
        res = self.client.get("/cafes/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["count"], 2)

    def test_anonymous_cannot_create_or_delete_cafes(self):
        self.assertIn(self.client.post("/cafes/", {"name": "X"}).status_code, (401, 403))
        cafe = Cafe.objects.first()
        self.assertIn(self.client.delete(f"/cafes/{cafe.id}/").status_code, (401, 403))
        self.assertEqual(Cafe.objects.count(), 2)

    def test_filter_by_service(self):
        res = self.client.get("/cafes/", {"services": "wi-fi"})
        self.assertEqual([c["name"] for c in res.data["results"]], ["Tinatangi Cafe"])

    def test_filter_by_opening_hours_handles_midnight_closing(self):
        res = self.client.get("/cafes/", {"opening_hours": "9PM"})
        self.assertEqual([c["name"] for c in res.data["results"]], ["Tinatangi Cafe"])


class ReviewAndFavoriteTests(APITestCase):
    def setUp(self):
        self.cafe = Cafe.objects.create(name="Tinatangi Cafe", opening_hours="7AM - 12MN")
        self.ana = make_user("ana")
        self.ben = make_user("ben")

    def auth(self, user):
        token, _ = Token.objects.get_or_create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

    def test_anonymous_review_is_rejected(self):
        res = self.client.post("/reviews/", {"cafe": self.cafe.id, "rating": 5})
        self.assertIn(res.status_code, (401, 403))

    def test_reviews_update_cafe_rating(self):
        self.auth(self.ana)
        self.assertEqual(self.client.post("/reviews/", {"cafe": self.cafe.id, "rating": 5}).status_code, 201)
        self.auth(self.ben)
        res = self.client.post("/reviews/", {"cafe": self.cafe.id, "rating": 2})
        self.cafe.refresh_from_db()
        self.assertEqual((self.cafe.total_reviews, self.cafe.average_rating), (2, 3.5))
        self.client.delete(f"/reviews/{res.data['id']}/")
        self.cafe.refresh_from_db()
        self.assertEqual((self.cafe.total_reviews, self.cafe.average_rating), (1, 5.0))

    def test_rating_must_be_between_1_and_5(self):
        self.auth(self.ana)
        self.assertEqual(self.client.post("/reviews/", {"cafe": self.cafe.id, "rating": 6}).status_code, 400)

    def test_only_author_can_edit_review(self):
        self.auth(self.ana)
        review_id = self.client.post("/reviews/", {"cafe": self.cafe.id, "rating": 4}).data["id"]
        self.auth(self.ben)
        self.assertEqual(self.client.patch(f"/reviews/{review_id}/", {"rating": 1}).status_code, 403)
        self.assertEqual(self.client.delete(f"/reviews/{review_id}/").status_code, 403)

    def test_favorite_toggle(self):
        self.auth(self.ana)
        self.assertEqual(self.client.post(f"/favorite/toggle/{self.cafe.id}/").status_code, 201)
        self.assertEqual(len(self.client.get("/favorite/user/").data["results"]), 1)
        self.assertEqual(self.client.post(f"/favorite/toggle/{self.cafe.id}/").status_code, 200)
        self.assertEqual(self.client.post("/favorite/toggle/9999/").status_code, 404)

    def test_reviews_can_be_filtered_by_cafe(self):
        other = Cafe.objects.create(name="Early Bird", opening_hours="6AM - 2PM")
        self.auth(self.ana)
        self.client.post("/reviews/", {"cafe": self.cafe.id, "rating": 5})
        self.client.post("/reviews/", {"cafe": other.id, "rating": 3})
        res = self.client.get("/reviews/", {"cafe": other.id})
        self.assertEqual([r["cafe"] for r in res.data["results"]], [other.id])
