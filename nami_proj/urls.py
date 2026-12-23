"""
URL configuration for nami_proj project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from dashboard.views import (
    about,
    course_api_detail,
    course_detail,
    course_delete,
    course_update,
    courses,
    courses_api,
    dashboard,
    login_view,
    logout_view,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('', dashboard, name='dashboard'),
    path('about/', about, name='about'),
    path('courses/', courses, name='courses'),
    path('courses/<int:pk>/', course_detail, name='course_detail'),
    path('courses/<int:pk>/edit/', course_update, name='course_update'),
    path('courses/<int:pk>/delete/', course_delete, name='course_delete'),
    path('api/courses/', courses_api, name='courses_api'),
    path('api/courses/<int:pk>/', course_api_detail, name='course_api_detail'),
]
