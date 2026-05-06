from django.shortcuts import render,redirect

# Create your views here.
from .models import Job,Applicant,Jobcompany,user

def home(request):
    return render(request, "home.html")


def jobs(request):
    Jobs = Job.objects.all()

    data = request.session.get('form_data', {})

    return render(request, "index1.html", {
        "Jobs": Jobs,
        "data": data
    })

def hi1(request):
    if'user_id' not in request.session:
        return redirect('login')
    
    user_id=request.session.get('user_id')
    a = Applicant.objects.all()
    return render(request,"index2.html",{"a":a})

def hi2(request):
    a=Jobcompany.objects.all()
    return render(request,"index3.html",{"a":a})

def hi3(request):
    a=user.objects.all()
    return render(request,"index4.html",{"a":a})

def users(request):
    if(request.method=="POST"):
        user_name=request.POST.get("user_name")
        user_password=request.POST.get("user_password")
        email = request.POST('email')
        b=user.objects.create(user_name=user_name,user_password=user_password,email=email)
        b.save()
    return render(request,"user.html",)



def register(request):
    if request.method == "POST":
        user_name = request.POST.get("user_name")
        user_password = request.POST.get("user_password")
        email = request.POST.get("email")

        if not email:
            return render(request, 'regis.html', {'error': 'Email is required'})

        if user.objects.filter(email=email).exists():
            return render(request, 'regis.html', {'error': 'Email already exists'})

        user.objects.create(
            user_name=user_name,
            user_password=user_password,
            email=email
        )

        return redirect('login')

    return render(request, "regis.html")


    

def login_page(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        data = user.objects.filter(user_name=username, user_password=password)

        if data.exists():
            u = data.first()
            request.session['user_id'] = u.user_id
            return redirect('jobs') 
        else:
            return render(request, "login.html", {"error": "Invalid login"})

    return render(request, "login.html")




from django.shortcuts import render, redirect, get_object_or_404
from .models import Job, Applicant

def apply_job(request, id):
    job = get_object_or_404(Job, id=id)

    if request.method == "POST":

        name = request.POST.get("Applicant_name", "").strip()
        email = request.POST.get("email", "").strip()
        skill_input = request.POST.get("domain_skill", "").strip()
        resume = request.FILES.get("resume")

       
        exp = (job.job_expectation or "").lower().replace("/", " ").replace(",", " ")
        skill = skill_input.lower().replace("/", " ").replace(",", " ")

        exp_list = [i for i in exp.split() if i]
        skill_list = [i for i in skill.split() if i]

        matched = []
        missing = []

        for e in exp_list:
            if any(e in s or s in e for s in skill_list):
                matched.append(e)
            else:
                missing.append(e)

        percent = int((len(matched) / len(exp_list)) * 100) if exp_list else 0

       
        applicant, created = Applicant.objects.get_or_create(
            email=email,
            job=job,
            defaults={
                "Applicant_name": name,
                "company": job.company,
                "job_name": job.job_name,
                "domain_skill": skill_input,
                "resume": resume,
                "job_status": "draft"
            }
        )

       
        if not created:
            applicant.Applicant_name = name
            applicant.domain_skill = skill_input
            if resume:
                applicant.resume = resume
            applicant.job_status = "draft"
            applicant.save()

        
        request.session['temp_apply_email'] = email
        request.session['job_id'] = job.id

        return render(request, "result.html", {
            "match": percent,
            "matched": matched,
            "missing": missing
        })

    return redirect('jobs')

def comregister(request):
    if request.method == "POST":
        company_name = request.POST.get("company_name")
        company_password = request.POST.get("company_password")

        if Jobcompany.objects.filter(company_name=company_name).exists():
            return render(request, "comreg.html", {'error': 'Company already exists'})

        Jobcompany.objects.create(
            company_name=company_name,
            company_password=company_password
        )

        return redirect("comlogin")

    return render(request, "comreg.html")


    

def comlogin(request):
    if request.method == "POST":
        company_name = request.POST.get("companyname")
        company_password = request.POST.get("companypassword")

        company = Jobcompany.objects.filter(
            company_name=company_name,
            company_password=company_password
        ).first()

        if company:
       
            request.session["company_id"] = company.company_id
            return redirect("company_dashboard")
        else:
            return render(request, "comlogin.html", {"error": "Invalid credentials"})

    return render(request, "comlogin.html")



def company_dashboard(request):
    company_id = request.session.get("company_id")

    if not company_id:
        return redirect("comlogin")

  
    applicants = Applicant.objects.filter(
        job__company_id=company_id
    )


    for a in applicants:
        try:
            if a.resume and a.resume.name:
                a.safe_resume = a.resume.url
            else:
                a.safe_resume = None
        except:
            a.safe_resume = None

    return render(request, "index3.html", {
        "applicants": applicants
    })


def approve_applicant(request, id):
    if 'company_id' not in request.session:
        return redirect("comlogin")

    applicant = Applicant.objects.get(id=id)
    applicant.job_status = "approved"
    applicant.save()

    return redirect("company_dashboard")


def reject_applicant(request, id):
    if 'company_id' not in request.session:
        return redirect("comlogin")

    applicant = Applicant.objects.get(id=id)
    applicant.job_status = "rejected"
    applicant.save()

    return redirect("company_dashboard")



def myapplication(request):
    if 'user_id' not in request.session:
        return redirect('login')

    query = request.GET.get('q')

    if query:
        b = Applicant.objects.filter(Applicant_name__icontains=query)
    else:
        b = Applicant.objects.none()

    return render(request, "myapp.html", {"b": b})


def logout_view(request):
    request.session.flush()  
    return redirect('home')   


from .models import Job, Jobcompany

def calculate_match(expectation, skill):
    exp_set = set([i.strip().lower() for i in expectation.split(",") if i.strip()])
    skill_set = set([i.strip().lower() for i in skill.split(",") if i.strip()])

    if not exp_set:
        return 0, [], []

    matched = exp_set.intersection(skill_set)
    missing = exp_set - skill_set

    percentage = (len(matched) / len(exp_set)) * 100

    return round(percentage), list(matched), list(missing)


def back_to_form(request, id):
    job = Job.objects.get(id=id)
    data = request.session.get('form_data', {})

    return render(request, "apply.html", {
        "job": job,
        "data": data
    })


def confirm_apply(request):
    if request.method == "POST":

        email = request.session.get("temp_apply_email")
        job_id = request.session.get("job_id")

        if not email or not job_id:
            return redirect('jobs')

        applicant = Applicant.objects.filter(
            email=email,
            job_id=job_id
        ).first()  

        if applicant:
            applicant.job_status = "pending"
            applicant.save()

    return redirect('jobs')