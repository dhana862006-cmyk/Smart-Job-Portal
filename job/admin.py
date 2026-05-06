from django.contrib import admin

# Register your models here.
from .models import Job,Applicant,Jobcompany,user
admin.site.register(Job)
admin.site.register(Applicant)
admin.site.register(Jobcompany)
admin.site.register(user)
