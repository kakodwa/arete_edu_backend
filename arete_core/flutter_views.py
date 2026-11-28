from pathlib import Path
from django.conf import settings
from django.http import Http404
from django.shortcuts import render


def flutter_web(request):
    return render(request, 'flutter_web/index.html')