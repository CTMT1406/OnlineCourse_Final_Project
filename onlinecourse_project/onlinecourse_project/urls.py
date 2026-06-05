from django.contrib import admin
from django.urls import path, include
from onlinecourse import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='index'),
    path('onlinecourse/', include('onlinecourse.urls')),
]
