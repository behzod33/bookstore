from django.contrib.auth.forms import UserCreationForm

from .models import UserProfile


class SignUpForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = UserProfile
        fields = ['username', 'email', 'first_name', 'last_name', 'address', 'phone_number']
