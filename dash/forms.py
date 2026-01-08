
# from app.models import *
# from course_dashboard.models import *
from django import forms
# from dash.models import CustomUser
from .models import *


class CourseAddForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = [
            'title', 
            'description', 
            'image', 
            'fee',
            'admission_fee',
            'other_description', 
            'course_time', 
            'meta_title',  # Added new field for SEO Title
            'meta_description',  # Added new field for SEO Description
            'alt_text',
            'meta_keywords',
            'canonical_url',
            'priority',
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter course title',
                'required': True
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter course description',
                'rows': 4,
                'cols': 50,
                'required': True
            }),
            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'required': False
            }),
            'other_description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter additional details (optional)',
                'rows': 2,
                'cols': 50,
                'required': False
            }),
            'priority': forms.NumberInput(attrs={  # ✅ Widget for priority
                'class': 'form-control',
                'placeholder': 'Enter priority (lower = higher priority)',
                'required': True,
                'min': 0
            }),
            'course_time': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter course timing (e.g., 3 months)',
                'required': True
            }),
            'meta_title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'SEO Title (optional)',
                'required': False
            }),
            'meta_description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'SEO Description (optional)',
                'rows': 3,
                'cols': 50,
                'required': False
            }),
            'alt_text': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter image alt text'
            }),
            'canonical_url': forms.URLInput(attrs={
                'class': 'form-control','placeholder': 'Enter Canonical url'
            }),
            'meta_keywords': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter image alt text'
            }),
        }

    # def clean_slug(self):
    #     slug = self.cleaned_data.get('slug')
    #     if not slug:
    #         raise forms.ValidationError("Slug cannot be empty")
    #     return slug




class BlogForm(forms.ModelForm):
    class Meta:
        model = Blog
        fields = ['image', 'heading', 'description', 'body', 'published_at', 'category', 'pinned', 'meta_title','canonical_url', 'meta_description','alt_text','meta_keywords']  # Added new fields
        widgets = {
            'heading': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter the blog title'}),
            'description': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Short description'}),
            'body': forms.Textarea(attrs={'class': 'form-control'}),
            'category': forms.TextInput(attrs={'class': 'form-control'}),
            'pinned': forms.Select(attrs={'class': 'form-control'}), 
            'published_at': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'meta_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter the meta title'}),  # Added widget for meta_title
            'meta_description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter the meta description'}),  # Added widget for meta_description
            'meta_keywords': forms.TextInput(attrs={'class': 'form-control','placeholder': 'Enter image alt text'}),
            'alt_text': forms.TextInput(attrs={'class': 'form-control','placeholder': 'Enter image alt text'}),
                        'canonical_url': forms.URLInput(attrs={
                'class': 'form-control','placeholder': 'Enter Canonical url'
            }),
        }


class RobotsTxtForm(forms.ModelForm):
    class Meta:
        model = RobotsTxt
        fields = ['content']  
        widgets = {
            'content': forms.Textarea(attrs={'cols': 50, 'rows': 20}),          
        }

#            COURSE DAHSBOARD


# class CourseDetailsForm(forms.ModelForm):
#     class Meta:
#         model = CourseDetails
#         fields = ['course_name', 'syllubus', 'cover_image', 'course_description', 'intro_video']
#         widgets = {
#             'course_name': forms.Select(attrs={'class': 'form-control'}),
#             'course_description': forms.Textarea(attrs={'rows': 4, 'cols': 40, 'class': 'form-control'}),
#             'cover_image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
#             'syllubus': forms.ClearableFileInput(attrs={'class': 'form-control'}),
#             'intro_video': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Enter the edited url'}),
#         }
#         help_texts = {
#             'course_name': "Select a recorded class that hasn't been added yet.",
#             'syllubus': "Upload a PDF file containing the course syllabus. (Max size: 5MB)",
#             'cover_image': "Upload an image that represents the course (JPG, PNG). Recommended size: 1280x720px.",
#             'course_description': "Provide a brief description of the course.",
#             'intro_video': "Optional: Upload an introductory video for the course (MP4 format, max size: 50MB).",
#         }

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)

#         recorded_course_type = "Recorded"  # Make sure this matches exactly

#         # Get all recorded courses
#         recorded_courses = FeeType.objects.filter(course_type__name=recorded_course_type)

#         # # Debug: Check if recorded_courses is empty
#         # print("Recorded Courses:", list(recorded_courses))

#         # Check if the form is updating an existing instance
#         if self.instance and self.instance.pk:
#             # print("Form is updating an existing instance.")
#             self.fields['course_name'].queryset = recorded_courses

#             # Make file fields optional when updating
#             self.fields['cover_image'].required = False
#             self.fields['syllubus'].required = False
#             self.fields['intro_video'].required = False
#         else:
#             # print("Form is creating a new instance.")
#             used_courses = CourseDetails.objects.values_list('course_name_id', flat=True)

#             # Debug: Check which courses are already used
#             # print("Used Courses:", list(used_courses))

#             self.fields['course_name'].queryset = recorded_courses.exclude(id__in=list(used_courses))


# class ModuleDetailsForm(forms.ModelForm):
#     class Meta:
#         model = ModuleDetails
#         fields = ['course', 'parent_module', 'module_title']
#         widgets = {
#             'course': forms.Select(attrs={'class': 'form-control'}),
#             'parent_module': forms.Select(attrs={'class': 'form-control'}),
#             'module_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter module title'}),
#         }


# class CourseVideosForm(forms.ModelForm):
#     class Meta:
#         model = CourseVideos
#         fields = ['course_name', 'module', 'unit_title', 'course_video', 'time_duration', 'description', 'task', 'task_time_limit']
        
#         widgets = {
#             'course_name': forms.Select(attrs={'class': 'form-control'}),
#             'module': forms.Select(attrs={'class': 'form-control'}),
#             'unit_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Unit Title'}),
#             'course_video': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Enter the edited url'}),
#             'time_duration': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'placeholder': 'Time in minutes'}),
#             'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Enter description'}),
#             'task': forms.ClearableFileInput(attrs={'class': 'form-control'}),
#             'task_time_limit': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'placeholder': 'Time in hours'}),
#         }


from .models import SeoWork

class SeoWorkForm(forms.ModelForm):
    class Meta:
        model = SeoWork
        fields = '__all__'
        # exclude = ['page']
        widgets = {
            'meta_title': forms.TextInput(attrs={'class': 'form-control'}),
            'meta_description': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'meta_keywords': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'alt_text': forms.TextInput(attrs={'class': 'form-control','placeholder': 'Enter image alt text'}),
            'google_analytics_code': forms.Textarea(attrs={'class': 'form-control','placeholder': 'Paste your Google Analytics script here','rows': 5, 'style': 'font-family: monospace;'
            }),
            'canonical_url': forms.URLInput(attrs={'class': 'form-control','placeholder': 'Enter Canonical url'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        instance = kwargs.get('instance')
        # Only show google_analytics_code if page is 'home'
        if not instance or instance.page != 'home':
            self.fields.pop('google_analytics_code', None)