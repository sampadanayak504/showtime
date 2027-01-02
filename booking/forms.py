from django import forms
from django.contrib.auth.forms import UserCreationForm


class SignupForm(UserCreationForm):
    email = forms.EmailField(help_text="Tickets are sent here.")

    class Meta(UserCreationForm.Meta):
        fields = ("username", "email")