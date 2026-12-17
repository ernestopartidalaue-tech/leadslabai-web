from django.contrib import admin
from django.urls import path
from django.views.generic import RedirectView
from web import views as v
urlpatterns=[
 path('',RedirectView.as_view(url='/es-mx/')),
 path('admin/',admin.site.urls),
 path('robots.txt',v.robots),path('sitemap.xml',v.sitemap),
 path('photo/<str:kind>/<int:pk>/',v.photo),
 path('<str:lang>/',v.page),
 path('<str:lang>/<slug:section>/',v.page),
 path('<str:lang>/<slug:section>/<slug:slug>/',v.page)]
