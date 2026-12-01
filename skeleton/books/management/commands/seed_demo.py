from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from books.models import Book, Thread, Comment


class Command(BaseCommand):
    help = "로컬 확인용 계정과 독서 기록을 생성합니다. 기존 데이터는 덮어쓰지 않습니다."

    def handle(self, *args, **options):
        users = []
        for name in ["reader", "bookmate"]:
            user, created = get_user_model().objects.get_or_create(username=name, defaults={"weekly_avg_reading_time": 5, "annual_reading_amount": 24})
            if created:
                user.set_password("readbook1027!")
                user.save()
            users.append(user)
        book = Book.objects.order_by("pk").first()
        if not book:
            self.stderr.write("먼저 loaddata categories books를 실행해 주세요.")
            return
        thread, _ = Thread.objects.get_or_create(book=book, user=users[1], title="마지막 장을 덮고 나서", defaults={"content": "책을 읽는 동안 익숙하게 생각했던 것들을 다시 돌아보게 됐다.\n좋은 문장을 따로 적어 두고, 시간이 지난 뒤에 한 번 더 읽어 보고 싶다.\n같은 책을 읽은 다른 사람들은 어떤 부분이 기억에 남았는지도 궁금하다."})
        Comment.objects.get_or_create(thread=thread, user=users[1], content="여러분은 어떤 장면이 가장 기억에 남았나요?")
        self.stdout.write(self.style.SUCCESS(f"데모 계정: reader / bookmate, 초기 비밀번호: readbook1027! | 쓰레드: /books/{book.pk}/thread/{thread.pk}/"))
