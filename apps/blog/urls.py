from django.urls import path
from .views import BlogView, BlogDetailView

urlpatterns = [
    path('blogs/', BlogView.as_view(), name='blog-list'),
    # path('blog/create/', BlogView.as_view(), name='blog-create'),
    # path('blog/update/<int:pk>/', BlogView.as_view(), name='blog-update'),
    # path('blog/delete/<int:pk>/', BlogView.as_view(), name='blog-delete'),
    path('blog/<int:pk>/', BlogDetailView.as_view(), name='blog-detail'),
]
