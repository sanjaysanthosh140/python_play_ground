from django.shortcuts import render,redirect, get_object_or_404
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
# from app.decroters import 
from django.views import View
from .forms import *
from django.contrib.auth import authenticate,login,logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils.decorators import method_decorator
import os
from django.conf import settings
import requests
from django.core.mail import send_mail




# Create your views here.
def index(request):

    courses = Course.objects.all()
    # context = {'title': 'Home Page', 'message': 'Welcome to my site!'}
    # courses = Course.objects.prefetch_related('fee_types__course_type')
    # for course in courses:
    #     # print(f"Course_title: {course.title}")
    #     # print(f"Course_description: {course.description}")
    #     # print()

    #     # Fetch all related FeeTypes
    #     fee_types = course.fee_types.all()
        # for fee_type in fee_types:
        #     print(f"Course_type: {fee_type.course_type.name}")
        #     print(f"course_fee: {fee_type.fee}")
        #     print()

        # print("-----------------------------------------------")
    context = {'title': 'Home Page', 'message': 'Welcome to my site!', 'courses': courses}
    return render(request, 'index.html', context)



def contact(request):

    # Fetch all courses for contact page context
    courses = Course.objects.all()
    context = {'title': 'Home Page', 'message': 'Welcome to my site!', 'courses': courses}
    
    return render(request, 'contact.html', context)


def about(request):
    # courses = Course.objects.prefetch_related('fee_types__course_type')

    # for course in courses:
    #     # print(f"Course_title: {course.title}")
    #     # print(f"Course_description: {course.description}")
    #     # print()

    #     # Fetch all related FeeTypes
    #     fee_types = course.fee_types.all()
        # for fee_type in fee_types:
        #     print(f"Course_type: {fee_type.course_type.name}")
        #     print(f"course_fee: {fee_type.fee}")
        #     print()

        # print("-----------------------------------------------")
    # Fetch all courses (include in About page)
    courses = Course.objects.all()
    context = {'title': 'Home Page', 'message': 'Welcome to my site!', 'courses': courses}
    return render(request, 'about.html', context)
    
    

def courses(request):

    # courses = Course.objects.prefetch_related('fee_types__course_type')
    courses = Course.objects.all()
    print(courses,"=================courses=====================")
    # for course in courses:
    #     # print(f"Course_title: {course.title}")
    #     # print(f"Course_description: {course.description}")
    #     # print()

    #     # Fetch all related FeeTypes
    #     fee_types = course.fee_types.all()
        # for fee_type in fee_types:
        #     print(f"Course_type: {fee_type.course_type.name}")
        #     print(f"course_fee: {fee_type.fee}")
        #     print()

        # print("-----------------------------------------------")
    context = {'title': 'Home Page', 'message': 'Welcome to my site!','courses': courses}
    return render(request, 'courses.html', context)

def course_detail(request, course_slug):

    # courses = Course.objects.all()
   
    data = get_object_or_404(Course, slug=course_slug)
    print(data.fee)
    courses = Course.objects.all()
    
    context = {
        'title': data.title,'data': data,'courses': courses}
    return render(request, 'course_detail.html', context)

def blog_detail(request, blog_slug):

    # courses = Course.objects.all()
   
    blog = get_object_or_404(Blog, slug=blog_slug)
    courses = Course.objects.all()

    
    context = {
        'title':  blog.meta_title or blog.heading,'blog': blog,'courses': courses}
    return render(request, 'blogs/blog_detail.html', context)


def emailsent(request):
    if request.method == 'POST':

        # recaptcha_response = request.POST.get('g-recaptcha-response')
        # print(recaptcha_response,"===================recaptcha_response====================")   
        # data = {
        #     'secret': settings.RECAPTCHA_PRIVATE_KEY,
        #     'response': recaptcha_response
        # }
        # r = requests.post('https://www.google.com/recaptcha/api/siteverify', data=data)
        # result = r.json()

        # if result.get('success'):
            # Process form data
        
        name = request.POST.get("name")

        email = request.POST.get("email")

        subject = request.POST.get("subject")

        message = request.POST.get("message")

        print(f"name = {name},email = {email}, subject = {subject} message = {message}")

        try:
            send_mail(
                subject=f"Requesting for Contact us from {name}",
                message=f"Name:- {name}\n" + f"Email:- {email}\n" + f"Message:- {message}\n" +  f"Subject:- {subject}",
                from_email=name,
                recipient_list=['info@imatglobal.com'],
            )
            

            # test
            print("successess")
            messages.success(request, "Your message has been sent successfully!")           
        except Exception as e:
            print(f"Error: {e}")
            messages.error(request, "There was an error sending your message. Please try again.")
        # else:
        #     messages.error(request, "Captcha Error. Please try again.")

    context = {'title': 'Home Page', 'message': 'Welcome to my site!'}
    return redirect('contact')


def blog(request):


    blogs = Blog.objects.all().order_by("-created_at")
    has_pinned = blogs.filter(pinned = "pin").exists()

    print(blogs,"=================blogs=====================")
    courses = Course.objects.all()
    
    context = {
        'title': 'Blog List','blogs': blogs , "pin":has_pinned,'courses': courses
    }
    # print(has_pinned,"&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&")
    return render(request, 'blogs/blog.html',context)


def privacy(request):

    courses = Course.objects.all()

    context = {'title': 'Home Page', 'message': 'Welcome to my site!', 'courses': courses}
    
    return render(request,'privacy.html', context)


def message(request):
    if request.method == 'POST':
        # recaptcha_response = request.POST.get('g-recaptcha-response')
        # data = {
        #     'secret': settings.RECAPTCHA_PRIVATE_KEY,
        #     'response': recaptcha_response
        # }
        # r = requests.post('https://www.google.com/recaptcha/api/siteverify', data=data)
        # result = r.json()

        # if result.get('success'):
        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        course_id = request.POST.get("course")

        course = Course.objects.filter(id=course_id).first()
        message_text = request.POST.get("message")

        try:
            send_mail(
                subject=f"Requesting for Contact from {name}",
                message=f"Name: {name}\nEmail: {email}\nPhone: {phone}\nCourse: {course.title if course else 'N/A'}\nMessage: {message_text}",
                from_email=email,
                recipient_list=['info@imatglobal.com'],  
            )
            messages.success(request, "Your message has been sent successfully!")
        except Exception as e:
            print(f"Error: {e}")
            messages.error(request, "There was an error sending your message. Please try again.")
        # else:
        #     messages.error(request, "Captcha Error. Please try again.")

    return redirect('course')





#****************************************************************************


class AdminDashboard(LoginRequiredMixin, View):
    login_url = 'login'  # redirect here if not logged in
    redirect_field_name = 'next'

    def get(self, request, *args, **kwargs):
        form = CourseAddForm()
        # form2 = CourseTypeForm()
        # form3 = CourseModeForm()
        qs = Course.objects.all()
        # qs2 = FeeType.objects.all()
        blog_form = BlogForm()
        blog = Blog.objects.all()
        robot_form = RobotsTxtForm()
        robot = RobotsTxt.objects.all()

        # Seo 
        seo_form = SeoWorkForm()
        seo = SeoWork.objects.all()

        # Course Dashboard 
        # course_detail = CourseDetailsForm()
        # course_module = ModuleDetailsForm()
        # course_video = CourseVideosForm()

        # Fetching data for admin display
        # course_details_list = CourseDetails.objects.all()
        # module_details_list = ModuleDetails.objects.all()
        # course_videos_list = CourseVideos.objects.all()
        # purchased_courses_list = PurchasedCourse.objects.all()

        context = {
            "form": form, 
            # "course_type": form2, 
            # "course_mode": form3,
            "data": qs, 
            # "data2": qs2,
            "blog": blog_form, 
            "blogs": blog,
            "robot": robot_form, 
            "robots": robot,
            "seo_from":seo_form,
            "seo":seo,
            
            # "course_detail": course_detail, 
            # "course_module": course_module,
            # "course_video": course_video, 
            
            # Adding models data to the context
            # "course_details_list": course_details_list,
            # "module_details_list": module_details_list,
            # "course_videos_list": course_videos_list,
            # "purchased_courses_list": purchased_courses_list,
        }

        return render(request, 'test.html', context)


    def post(self, request, *args, **kwargs):
        form = CourseAddForm(request.POST, request.FILES)
        # form2 = CourseTypeForm(request.POST, request.FILES)
        # form3 = CourseModeForm(request.POST, request.FILES)
        blog_form = BlogForm(request.POST, request.FILES)
        robot_form = RobotsTxtForm(request.POST, request.FILES)
        # course_detail = CourseDetailsForm(request.POST, request.FILES)
        # course_module = ModuleDetailsForm(request.POST)
        # course_video = CourseVideosForm(request.POST, request.FILES)

        seo_form = SeoWorkForm(request.POST)

        success_message = None

        if blog_form.is_valid():
            blog_form.save()
            messages.success(request, "Blog added successfully!")
            return redirect("test")

        if form.is_valid():
            form.save()
            messages.success(request, "Course added successfully!")
            return redirect("test")
        
        # if form2.is_valid():
        #     form2.save()
        #     messages.success(request, "Course Type added successfully!")
        #     return redirect("test")

        # if form3.is_valid():
        #     form3.save()
        #     messages.success(request, "Course Mode added successfully!")
        #     return redirect("test")
        
        if robot_form.is_valid():
            robot_form.save()
            messages.success(request, "Robots.txt updated successfully!")
            return redirect("test")
        
        # if course_detail.is_valid():
        #     course_detail.save()
        #     messages.success(request, "Course Details added successfully!")
        #     return redirect("test")
        
        # if course_module.is_valid():
        #     course_module.save()
        #     messages.success(request, "Course Module added successfully!")
        #     return redirect("test")
        
        # if course_video.is_valid():
        #     course_video.save()
        #     messages.success(request, "Course Video added successfully!")
        #     return redirect("test")
        
        if seo_form.is_valid():
            seo_form.save()
            messages.success(request, "Seo added successfully!")
            return redirect("test")

        messages.error(request, "There was an error submitting the form. Please check the details.")

        return render(request, "test.html", {
            "form": form, 
            "blog": blog_form, 
            "robot": robot_form,
            "seo_from":seo_form
        })


def signin(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "").strip()

        if not username or not password:
            messages.error(request, "Please enter both username and password.")
            return render(request, "login.html")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect("test")  # redirect to your admin dashboard or home
        else:
            messages.error(request, "Invalid username or password. Please try again.")
            return render(request, "login.html")

    # For GET requests
    context = {"title": "Login", "message": "Welcome to MyEcard!"}
    return render(request, "login.html", context)




class SignoutView(LoginRequiredMixin, View):
    login_url = 'login'
    redirect_field_name = 'next'

    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            session_key = request.session.session_key  # Get session key before logout
            logout(request)  # Log out the user

            # Delete session from `project_1` database if exists
            Session.objects.using("project_1").filter(session_key=session_key).delete()

            messages.success(request, "You have been successfully logged out.")

        return redirect("login") 


class BlogUpdateView(LoginRequiredMixin, View):
    login_url = 'login'
    redirect_field_name = 'next'

    def get(self, request, *args, **kwargs):
        id = kwargs.get("pk")
        qs = get_object_or_404(Blog, id=id)
        form = BlogForm(instance=qs)

        return render(request, "blogs/blog_update.html", {"form": form})

    def post(self, request, *args, **kwargs):
        id = kwargs.get("pk")
        qs = get_object_or_404(Blog, id=id)
        form = BlogForm(request.POST, request.FILES, instance=qs)

        if form.is_valid():
            form.save()
            messages.success(request, "Blog updated successfully!")  # Success message
            return redirect("test")
        
        messages.error(request, "Error updating the blog. Please try again.")  # Error message
        return render(request, "blogs/blog_update.html", {"form": form})



class BlogDeleteView(LoginRequiredMixin, View):
    login_url = 'login'
    redirect_field_name = 'next'

    def post(self, request, *args, **kwargs):
        blog = get_object_or_404(Blog, id=kwargs.get("pk"))

        # Delete image file if exists
        if blog.image:
            image_path = os.path.join(settings.MEDIA_ROOT, str(blog.image))
            if os.path.exists(image_path):
                os.remove(image_path)  # Delete the image from storage
        
        blog.delete()
        messages.success(request, "Blog deleted successfully!")  # Success message
        return redirect("test")


# Course and Course type delete View

class CourseTypeDeleteView(LoginRequiredMixin, View):
    login_url = 'login'
    redirect_field_name = 'next'

    def post(self, request, *args, **kwargs):
        
        course_type = get_object_or_404(FeeType, id=kwargs.get("pk"))
        

        course_type.delete()

        messages.success(request, "Course type deleted successfully.")
        return redirect("test")
       

class CourseDeleteView(LoginRequiredMixin, View):
    login_url = 'login'
    redirect_field_name = 'next'

    def post(self, request, *args, **kwargs):
        course = get_object_or_404(Course, id=kwargs.get("pk"))
        course.delete()
        messages.success(request, "Course type deleted successfully.")
        return redirect("test")



class CourseUpdateView(LoginRequiredMixin, View):
    login_url = 'login'
    redirect_field_name = 'next'

    def get(self, request, *args, **kwargs):
        id = kwargs.get("pk")
        qs = get_object_or_404(Course, id=id)
        form = CourseAddForm(instance=qs)
        return render(request, "course_all/course_update.html", {"form": form})

    def post(self, request, *args, **kwargs):
        id = kwargs.get("pk")
        qs = get_object_or_404(Course, id=id)
        form = CourseAddForm(request.POST, request.FILES, instance=qs)

        if form.is_valid():
            form.save()
            messages.success(request, "Course updated successfully!")
            return redirect("test")

        messages.error(request, "Failed to update course. Please check the form.")
        return render(request, "course_all/course_update.html", {"form": form})