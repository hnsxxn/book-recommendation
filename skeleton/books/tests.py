from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Book, Category, Thread, Comment


class RequiredFeaturesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.reader = User.objects.create_user(username="reader", password="test-pass-1027")
        cls.writer = User.objects.create_user(username="writer", password="test-pass-1027")
        cls.category = Category.objects.create(name="소설")
        other = Category.objects.create(name="경제")
        fields = dict(description="책 설명", isbn="123", cover="https://example.com/a.jpg", publisher="출판사", pub_date="2026-01-01", author="작가", author_info="소개", author_photo="", customer_review_rank=9, subTitle="")
        cls.book = Book.objects.create(category=cls.category, title="첫 번째 책", **fields)
        cls.other_book = Book.objects.create(category=other, title="두 번째 책", **fields)
        cls.thread = Thread.objects.create(book=cls.book, user=cls.writer, title="독서 기록", content="본문")

    def url(self, name, pk=None):
        return reverse("books:" + name, args=[self.book.pk, pk or self.thread.pk])

    def test_public_list_and_filter(self):
        response = self.client.get(reverse("books:index"))
        self.assertContains(response, self.book.title)
        self.assertContains(response, self.other_book.title)
        endpoint = reverse("books:filter_category")
        self.assertEqual(len(self.client.get(endpoint).json()["books"]), 2)
        self.assertEqual(self.client.get(endpoint, {"category": "소설"}).json()["books"][0]["id"], self.book.pk)
        self.assertEqual(self.client.get(endpoint, {"category": "없는 장르"}).json()["books"], [])

    def test_follow_toggle_and_self_follow(self):
        self.client.force_login(self.reader)
        endpoint = reverse("accounts:follow", args=[self.writer.pk])
        self.assertEqual(self.client.post(endpoint).json()["followers_count"], 1)
        self.assertFalse(self.client.post(endpoint).json()["is_followed"])
        self.assertEqual(self.client.post(reverse("accounts:follow", args=[self.reader.pk])).status_code, 400)
        self.assertFalse(self.reader.followings.exists())

    def test_like_toggle_and_book_scope(self):
        self.client.force_login(self.reader)
        self.assertEqual(self.client.post(self.url("likes")).json()["likes_count"], 1)
        self.assertEqual(self.client.post(self.url("likes")).json()["likes_count"], 0)
        self.assertEqual(self.client.post(reverse("books:likes", args=[self.other_book.pk, self.thread.pk])).status_code, 404)

    def test_comments_validation_and_ownership(self):
        self.client.force_login(self.reader)
        endpoint = self.url("create_comment")
        for content in ["", "   ", "a" * 101]:
            self.assertEqual(self.client.post(endpoint, {"content": content}).status_code, 400)
        response = self.client.post(endpoint, {"content": "<script>alert(1)</script>"})
        self.assertEqual(response.status_code, 201)
        pk = response.json()["id"]
        self.assertContains(self.client.get(self.url("thread_detail")), "&lt;script&gt;")
        self.client.force_login(self.writer)
        self.assertEqual(self.client.post(self.url("delete_comment", pk)).status_code, 403)
        self.assertTrue(Comment.objects.filter(pk=pk).exists())
        self.client.force_login(self.reader)
        self.assertEqual(self.client.post(self.url("delete_comment", pk)).json()["count"], 0)

    def test_anonymous_and_http_methods(self):
        endpoints = [self.url("likes"), self.url("create_comment"), self.url("delete_comment", 1), reverse("accounts:follow", args=[self.writer.pk])]
        for endpoint in endpoints:
            self.assertEqual(self.client.post(endpoint).status_code, 401)
            self.assertEqual(self.client.get(endpoint).status_code, 405)

    def test_csrf_is_required(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.reader)
        self.assertEqual(client.post(self.url("likes")).status_code, 403)

    def test_thread_create_update_delete_without_api_key(self):
        self.client.force_login(self.reader)
        response = self.client.post(reverse("books:thread_create", args=[self.book.pk]), {"title": "새 기록", "content": "감상", "reading_date": "2026-11-27"})
        self.assertEqual(response.status_code, 302)
        thread = Thread.objects.get(title="새 기록")
        self.client.post(self.url("thread_update", thread.pk), {"title": "수정 기록", "content": "수정", "reading_date": "2026-11-27"})
        thread.refresh_from_db()
        self.assertEqual(thread.title, "수정 기록")
        self.client.post(self.url("thread_delete", thread.pk))
        self.assertFalse(Thread.objects.filter(pk=thread.pk).exists())
