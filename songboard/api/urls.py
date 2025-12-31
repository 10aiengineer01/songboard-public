from django.contrib import admin
from django.urls import path, include
from songs import views as song_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', song_views.submit_song, name='submit_song'),
    path('songs/', song_views.song_list, name='song_list'),
    path('songs/partial', song_views.song_list_partial, name='song_list_partial'),
    path('songs/<int:pk>/delete', song_views.song_delete, name='song_delete'),
    path('accounts/', include('django.contrib.auth.urls')),
]
