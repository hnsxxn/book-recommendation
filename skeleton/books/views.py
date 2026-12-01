from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import (
    require_http_methods,
    require_safe,
    require_POST,
)
from django.contrib.auth.decorators import login_required

from .models import Category
from .models import Book, Thread, Comment
from .forms import ThreadForm, CommentForm


# Index 페이지
@require_safe
def index(request):
    return render(request, "books/index.html", {"books": Book.objects.select_related("category").all(), "categories": Category.objects.all()})

# 장르별 필터링
@require_safe
def filter_category(request):
    books = Book.objects.select_related("category").all()
    category = request.GET.get("category", "")
    if category:
        books = books.filter(category__name=category)
    return JsonResponse({"books": list(books.values("id", "title", "description", "cover", "author", "category__name"))})

@require_safe
def detail(request, book_pk):
    book = get_object_or_404(Book, pk=book_pk)
    context = {
        "book": book,
    }
    return render(request, "books/detail.html", context)

@login_required
@require_http_methods(["GET", "POST"])
def thread_create(request, book_pk):
    book = get_object_or_404(Book, pk=book_pk)
    if request.method == "POST":
        form = ThreadForm(request.POST, request.FILES)
        if form.is_valid():
            thread = form.save(commit=False)
            thread.book = book
            thread.user = request.user
            thread.save()

            return redirect("books:thread_detail", book.pk, thread.pk)
    else:
        form = ThreadForm()
    context = {
        "form": form,
        "book": book,
    }
    return render(request, "books/thread_create.html", context)


@login_required
@require_safe
def thread_detail(request, book_pk, thread_pk):
    book = get_object_or_404(Book, pk=book_pk)
    thread = get_object_or_404(Thread, pk=thread_pk, book_id=book_pk)
    comment_form = CommentForm()
    context = {
        "book" : book,
        "thread": thread,
        "comment_form" : comment_form,
    }
    return render(request, "books/thread_detail.html", context)



@login_required
@require_http_methods(["GET", "POST"])
def thread_update(request, book_pk, thread_pk):
    book = get_object_or_404(Book, pk=book_pk)
    thread = get_object_or_404(Thread, pk=thread_pk, book_id=book_pk)
    comment_form = CommentForm(request.POST)
    if thread.user == request.user:
        if request.method == "POST":
            form = ThreadForm(request.POST, request.FILES, instance=thread)
            if form.is_valid():
                form.save()  
                return redirect('books:thread_detail', book_pk=book.pk, thread_pk=thread.pk)
        else:
            form = ThreadForm(instance=thread)
    else :
        return redirect('books:index') 
    context = {
        "form": form,
        "book": book,
        "comment_form" : comment_form,
    }
    return render(request, "books/thread_update.html", context)


@login_required
@require_POST
def thread_delete(request, book_pk, thread_pk):
    thread = get_object_or_404(Thread, pk=thread_pk, book_id=book_pk)
    if thread.user == request.user:
        thread.delete()
    return redirect("books:detail", book_pk)


# 비동기 요청은 인증 실패도 JSON으로 응답한다.
def authentication_error(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "로그인 후 이용해 주세요."}, status=401)


@require_POST
def likes(request, book_pk, thread_pk):
    error = authentication_error(request)
    if error:
        return error
    thread = get_object_or_404(Thread, pk=thread_pk, book_id=book_pk)
    liked = thread.likes.filter(pk=request.user.pk).exists()
    if liked:
        thread.likes.remove(request.user)
    else:
        thread.likes.add(request.user)
    return JsonResponse({"is_liked": not liked, "likes_count": thread.likes.count()})


@require_POST
def create_comment(request, book_pk, thread_pk):
    error = authentication_error(request)
    if error:
        return error
    thread = get_object_or_404(Thread, pk=thread_pk, book_id=book_pk)
    form = CommentForm(request.POST)
    if not form.is_valid():
        return JsonResponse({"error": "댓글은 공백 없이 1~100자로 입력해 주세요.", "errors": form.errors}, status=400)
    comment = form.save(commit=False)
    comment.user = request.user
    comment.thread = thread
    comment.save()
    return JsonResponse({"id": comment.pk, "content": comment.content, "username": request.user.username, "count": thread.comments.count()}, status=201)


@require_POST
def delete_comment(request, book_pk, comment_pk):
    error = authentication_error(request)
    if error:
        return error
    comment = get_object_or_404(Comment, pk=comment_pk, thread__book_id=book_pk)
    if comment.user_id != request.user.pk:
        return JsonResponse({"error": "본인이 작성한 댓글만 삭제할 수 있습니다."}, status=403)
    thread = comment.thread
    comment.delete()
    return JsonResponse({"deleted": True, "count": thread.comments.count()})
