
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('auth/', include(('myluv_app.urls', 'myluv_app'), namespace='authentications')),
]
