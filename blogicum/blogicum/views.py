from django.http import HttpResponse
from django.shortcuts import render


def csrf_or_permission_denied(request, exception=None) -> HttpResponse:
    return render(request, 'pages/403.html', status=403)


def csrf_failure(request, reason='') -> HttpResponse:
    return render(request, 'pages/403.html', status=403)


def page_not_found(request, exception=None) -> HttpResponse:
    return render(request, 'pages/404.html', status=404)


def server_error(request) -> HttpResponse:
    return render(request, 'pages/500.html', status=500)
