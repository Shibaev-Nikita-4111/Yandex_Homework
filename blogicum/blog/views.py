from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import CommentForm, PostForm, ProfileForm, RegistrationForm
from .models import Category, Comment, Post


User = get_user_model()


def published_posts():
    return (
        Post.objects
        .filter(
            pub_date__lte=timezone.now(),
            is_published=True,
            category__is_published=True,
        )
        .select_related('author', 'category', 'location')
        .annotate(comment_count=Count('comments'))
    )


def paginate(request, object_list):
    from django.core.paginator import Paginator

    return Paginator(object_list, 10).get_page(request.GET.get('page'))


def index(request: HttpRequest) -> HttpResponse:
    return render(
        request,
        'blog/index.html',
        {'page_obj': paginate(request, published_posts())},
    )


def post_detail(request: HttpRequest, post_id: int) -> HttpResponse:
    post = get_object_or_404(
        Post.objects.select_related('author', 'category', 'location')
        .annotate(comment_count=Count('comments')),
        Q(pk=post_id)
        & (
            Q(
                pub_date__lte=timezone.now(),
                is_published=True,
                category__is_published=True,
            )
            | Q(author=request.user)
            if request.user.is_authenticated
            else Q(
                pub_date__lte=timezone.now(),
                is_published=True,
                category__is_published=True,
            )
        ),
    )
    form = CommentForm()
    return render(
        request,
        'blog/detail.html',
        {'post': post, 'form': form},
    )


def category_posts(request: HttpRequest, category_slug: str) -> HttpResponse:
    category = get_object_or_404(Category, slug=category_slug,
                                 is_published=True)
    page_obj = paginate(request, published_posts().filter(category=category))
    return render(
        request,
        'blog/category.html',
        {'category': category, 'page_obj': page_obj},
    )


def profile(request: HttpRequest, username: str) -> HttpResponse:
    profile_user = get_object_or_404(User, username=username)
    if request.user.is_authenticated and request.user == profile_user:
        posts = (
            Post.objects.filter(author=profile_user)
            .select_related('author', 'category', 'location')
            .annotate(comment_count=Count('comments'))
        )
    else:
        posts = published_posts().filter(author=profile_user)
    return render(
        request,
        'blog/profile.html',
        {
            'profile': profile_user,
            'page_obj': paginate(request, posts),
        },
    )


def registration(request: HttpRequest) -> HttpResponse:
    form = RegistrationForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('blog:index')
    return render(request, 'registration/registration.html', {'form': form})


@login_required
def edit_profile(request: HttpRequest) -> HttpResponse:
    form = ProfileForm(request.POST or None, instance=request.user)
    if form.is_valid():
        form.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/user.html', {'form': form})


@login_required
def create_post(request: HttpRequest) -> HttpResponse:
    form = PostForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_post(request: HttpRequest, post_id: int) -> HttpResponse:
    post = get_object_or_404(Post, id=post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)
    form = PostForm(request.POST or None, request.FILES or None,
                    instance=post)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request: HttpRequest, post_id: int) -> HttpResponse:
    post = get_object_or_404(Post, id=post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {'post': post})


@login_required
def add_comment(request: HttpRequest, post_id: int) -> HttpResponse:
    post = get_object_or_404(Post, id=post_id)
    form = CommentForm(request.POST or None)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
    return redirect('blog:post_detail', post_id=post_id)


@login_required
def edit_comment(request: HttpRequest, post_id: int,
                  comment_id: int) -> HttpResponse:
    comment = get_object_or_404(
        Comment,
        id=comment_id,
        post_id=post_id,
        author=request.user,
    )
    form = CommentForm(request.POST or None, instance=comment)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {'form': form})


@login_required
def delete_comment(request: HttpRequest, post_id: int,
                   comment_id: int) -> HttpResponse:
    comment = get_object_or_404(
        Comment,
        id=comment_id,
        post_id=post_id,
        author=request.user,
    )
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {'comment': comment})
