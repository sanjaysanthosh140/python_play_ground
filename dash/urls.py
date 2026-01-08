from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='home'),
    path('contact/', views.contact,name="contact"),
    path('about/', views.about,name="about"),
    path('email/', views.emailsent,name="email"),
    path('message/',views.message,name="message"),
    path('courses/', views.courses,name="course"),
    path('coursedetaile/<slug:course_slug>',views.course_detail,name="detail"),
    path('blogs/',views.blog,name="blog"),
    path('privacys/',views.privacy,name="privacy"),
    path('admin-dashboard/',views.AdminDashboard.as_view(),name="test"),
    path('login/',views.signin,name="login"),
    path('logout/',views.SignoutView.as_view(),name="logout"),

    path('coursetype/<int:pk>/delete/',views.CourseTypeDeleteView.as_view(), name="course_type_delete"),
    path('course/<int:pk>/delete/',views.CourseDeleteView.as_view(),name="course_delete"),
    path('course/<int:pk>/update/',views.CourseUpdateView.as_view(),name="course_update"),

    path('blogdetaile/<slug:blog_slug>',views.blog_detail,name="blog-detaile"),
    # path('blogadd/',views.BlogAddView.as_view(),name="blog-add"),
    path('blogupdate/<int:pk>/',views.BlogUpdateView.as_view(),name="blog-update"),
    path('blogdelete/<int:pk>/',views.BlogDeleteView.as_view(),name="blog-delete"),
]


