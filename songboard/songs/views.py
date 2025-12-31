from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from django.conf import settings
from django.core.cache import cache

from datetime import timedelta
from django.db.models import Q
from .forms import SongForm
from .models import Song


def _client_ip(request) -> str:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "").strip()


def _is_rate_limited(request) -> bool:
    limit = getattr(settings, "SONG_SUBMIT_LIMIT", 5)
    window = getattr(settings, "SONG_SUBMIT_WINDOW_SECONDS", 60)
    if limit <= 0 or window <= 0:
        return False
    ip = _client_ip(request) or "unknown"
    key = f"song_submit:{ip}"
    count = cache.get(key, 0)
    if count >= limit:
        return True
    cache.set(key, count + 1, timeout=window)
    return False


def _is_ajax(request) -> bool:
    return request.headers.get("x-requested-with") == "XMLHttpRequest"


def _staff_check(user) -> bool:
    return user.is_staff or user.is_superuser


def submit_song(request):
    if request.method == "POST":
        form = SongForm(request.POST)
        if _is_rate_limited(request):
            form.add_error(None, "Too many requests. Please try again soon.")
            return render(request, "songs/submit.html", {"form": form})
        if form.is_valid():
            if form.cleaned_data.get("website"):
                song = Song(
                    title=form.cleaned_data.get("title", "").strip(),
                    artist=form.cleaned_data.get("artist", "").strip(),
                )
                return render(request, "songs/thanks.html", {"song": song})

            title = form.cleaned_data["title"]
            artist = form.cleaned_data["artist"]

            existing_qs = (
                Song.objects.filter(title__iexact=title, artist__iexact=artist)
                .order_by("created_at", "id")
            )

            if existing_qs.exists():
                song = existing_qs.first()
                # Move up by one position in DJ view (oldest-first order)
                # Find the previous entry (one row above in ascending order)
                prev = (
                    Song.objects.filter(
                        Q(created_at__lt=song.created_at)
                        | (Q(created_at=song.created_at) & Q(id__lt=song.id))
                    )
                    .order_by("-created_at", "-id")
                    .first()
                )
                if prev is not None:
                    # Place just before previous by nudging timestamp by 1 microsecond
                    song.created_at = prev.created_at - timedelta(microseconds=1)
                    song.save(update_fields=["created_at"])
                # If already at top (no prev), do nothing
                return render(request, "songs/thanks.html", {"song": song})

            # No duplicate found -> create fresh entry
            song = form.save()
            return render(request, "songs/thanks.html", {"song": song})
    else:
        form = SongForm()
    return render(request, "songs/submit.html", {"form": form})


@login_required
def song_list(request):
    return render(request, "songs/list.html")


@login_required
def song_list_partial(request):
    # Oldest first for DJ view; ensures new entries append at bottom
    songs = Song.objects.order_by("created_at", "id")
    return render(request, "songs/_list.html", {"songs": songs})


@login_required
@require_POST
@user_passes_test(_staff_check, raise_exception=True)
def song_delete(request, pk: int):
    song = get_object_or_404(Song, pk=pk)
    song.delete()
    if _is_ajax(request):
        songs = Song.objects.order_by("created_at", "id")
        return render(request, "songs/_list.html", {"songs": songs})
    return redirect("song_list")
