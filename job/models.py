from django.db import models

# Create your models here.
class Job(models.Model):
    job_name=models.CharField(max_length=40)
    job_type=models.CharField(max_length=35)
    job_location=models.CharField(max_length=50)
    job_salary=models.CharField(max_length=30)
    job_expectation=models.CharField(max_length=50) 
    company = models.ForeignKey('Jobcompany', on_delete=models.CASCADE)
    def __str__(self):
      return str(self.company)  

class Applicant(models.Model):

    user=models.ForeignKey('user', on_delete=models.CASCADE, null=True, blank=True)
    job=models.ForeignKey(Job, on_delete=models.CASCADE)
    Applicant_name=models.CharField(max_length=30)
    email = models.EmailField()
    job_name=models.CharField(max_length=40)
    domain_skill=models.CharField(max_length=30)
    resume=models.FileField(upload_to="download")
    job_status=models.CharField(max_length=30, default="pending")
    # company=models.CharField(max_length=30)
    company = models.ForeignKey('Jobcompany', on_delete=models.CASCADE)
    def __str__(self):
        return self.Applicant_name


class Jobcompany(models.Model):
    company_id=models.AutoField(primary_key=True)
    company_name=models.CharField(max_length=40)
    company_password=models.CharField(max_length=30)
    def __str__(self):
        return self.company_name

class user(models.Model):
    user_id=models.AutoField(primary_key=True)
    user_name=models.CharField(max_length=30, unique=True)
    email = models.EmailField(unique=True)
    user_password=models.CharField()
    def __str__(self):
        return self.user_name