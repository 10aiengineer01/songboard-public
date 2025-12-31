from django import forms
from .models import Song


class SongForm(forms.ModelForm):
    website = forms.CharField(
        required=False,
        label="Leave this field empty",
        widget=forms.TextInput(
            attrs={
                "class": "hp-input",
                "autocomplete": "off",
                "tabindex": "-1",
                "aria-hidden": "true",
            }
        ),
    )

    class Meta:
        model = Song
        fields = ["title", "artist"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "autocomplete": "off"}),
            "artist": forms.TextInput(attrs={"class": "form-control", "autocomplete": "off"}),
        }

    def clean_title(self):
        value = self.cleaned_data.get("title", "")
        return value.strip()

    def clean_artist(self):
        value = self.cleaned_data.get("artist", "")
        return value.strip()
