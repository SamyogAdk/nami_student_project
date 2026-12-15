from django.shortcuts import render


def dashboard(request):
    available_books = ["Data Base", "Python", "JavaScript", "Django"]
    user = {"name": "John Doe", "email": "john.doe@example.com", "showEmail": True}
    return render(request, "home.html", {"user": user, 
                                         "available_books": available_books})


def about(request):
    user = {"name": "John Doe", "email": "john.doe@example.com", "showEmail": False}
    return render(request, "about.html", {"user": user})
