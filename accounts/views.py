
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import FarmerRegistrationForm


def register(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = FarmerRegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request,
                "Your farmer account has been created."
            )
            return redirect("home")
    else:
        form = FarmerRegistrationForm()

    return render(
        request,
        "registration/register.html",
        {"form": form}
    )


@login_required
def account_profile(request):
    return render(request, "registration/profile.html")
