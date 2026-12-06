from django.http import HttpResponse
from django.shortcuts import redirect, render
from .models import Customer, JobNotification, JobApplication, JobTrack,  SavedJob
from django.db.models import Q
from django.views.decorators.cache import never_cache

# Create your views here.
def index(request):
    return render(request, 'delivery/index.html')

def open_signup(request):
    return render(request, 'delivery/signup.html')

def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        user_type = request.POST.get('user_type', 'Job Seeker')

        if Customer.objects.filter(username=username).exists():
            return HttpResponse("Username already exists!")

        Customer.objects.create(
            username=username,
            password=password,
            email=email,
            phone=phone,
            address=address,
            user_type=user_type
        )

        return redirect('open_signin')

    return render(request, 'delivery/signup.html')
    
def open_signin(request):
    return render(request, 'delivery/signin.html')


def signin(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        try:
            customer = Customer.objects.get(
                username=username,
                password=password
            )

            request.session['customer_id'] = customer.id
            request.session['username'] = customer.username
            request.session['user_type'] = customer.user_type

            if customer.user_type == 'Admin':
                return redirect('admin_home')
            else:
                return redirect('jobseeker_home')

        except Customer.DoesNotExist:
            return HttpResponse("Invalid username or password!")

    return render(request, 'delivery/signin.html')


@never_cache
def signout(request):
    request.session.flush()
    return redirect('open_signin')

def open_add_job(request):
    if request.session.get('user_type') != 'Admin':
        return redirect('open_signin')

    return render(request, 'delivery/add_job.html')


def add_job(request):
    if request.session.get('user_type') != 'Admin':
        return redirect('open_signin')

    if request.method == 'POST':
        job_title = request.POST.get('job_title')
        company_name = request.POST.get('company_name')
        job_role = request.POST.get('job_role')
        employment_type = request.POST.get('employment_type')
        experience_required = request.POST.get('experience_required')
        required_skills = request.POST.get('required_skills')
        job_description = request.POST.get('job_description')
        salary_package = request.POST.get('salary_package')
        number_of_openings = request.POST.get('number_of_openings')
        application_deadline = request.POST.get('application_deadline')
        apply_link = request.POST.get('apply_link')
        job_location = request.POST.get('job_location')

        try:
            JobNotification.objects.get(
                job_title=job_title,
                company_name=company_name
            )
            return HttpResponse("Job notification already exists!")

        except JobNotification.DoesNotExist:
            job_notification = JobNotification.objects.create(
                job_title=job_title,
                company_name=company_name,
                job_description=job_description,
                job_role=job_role,
                employment_type=employment_type,
                experience_required=experience_required,
                required_skills=required_skills,
                salary_package=salary_package,
                number_of_openings=number_of_openings,
                application_deadline=application_deadline,
                apply_link=apply_link,
                job_location=job_location
            )

        return HttpResponse("Job notification added successfully!")

    return render(request, 'delivery/admin_home.html')


@never_cache
def admin_home(request):
    if request.session.get('user_type') != 'Admin':
        return redirect('open_signin')

    total_jobs = JobNotification.objects.count()

    active_jobs = JobNotification.objects.filter(
        job_status='Active'
    ).count()

    total_applications = JobApplication.objects.count()

    total_job_seekers = Customer.objects.filter(
        user_type='Job Seeker'
    ).count()

    return render(
        request,
        'delivery/admin_home.html',
        {
            'username': request.session.get('username'),
            'total_jobs': total_jobs,
            'active_jobs': active_jobs,
            'total_applications': total_applications,
            'total_job_seekers': total_job_seekers
        }
    )


def view_applications(request):

    if request.session.get('user_type') != 'Admin':
        return redirect('open_signin')

    applications = JobApplication.objects.select_related(
        'candidate', 'job'
    ).all().order_by('-applied_date')

    return render(
        request,
        'delivery/view_applications.html',
        {
            'applications': applications
        }
    )


def update_application_status(request, application_id):

    if request.session.get('user_type') != 'Admin':
        return redirect('open_signin')

    if request.method == 'POST':
        try:
            application = JobApplication.objects.get(
                id=application_id
            )

            status = request.POST.get('application_status')

            valid_status = [
                'Pending',
                'Shortlisted',
                'Rejected',
                'Selected'
            ]

            if status in valid_status:
                application.application_status = status
                application.save()

            return redirect('view_applications')

        except JobApplication.DoesNotExist:
            return HttpResponse("Application not found!")

    return redirect('view_applications')




@never_cache
def JobSeeker_home(request):
    if request.session.get('user_type') != 'Job Seeker':
        return redirect('open_signin')

    jobs = JobNotification.objects.all()

    keyword = request.GET.get('keyword', '')
    location = request.GET.get('location', '')
    skills = request.GET.get('skills', '')
    experience = request.GET.get('experience', '')
    employment_type = request.GET.get('employment_type', '')

    if keyword:
        jobs = jobs.filter(
            Q(job_title__icontains=keyword) |
            Q(company_name__icontains=keyword)
        )

    if location:
        jobs = jobs.filter(job_location__icontains=location)

    if skills:
        jobs = jobs.filter(required_skills__icontains=skills)

    if experience:
        jobs = jobs.filter(
            experience_required__icontains=experience
        )

    if employment_type:
        jobs = jobs.filter(employment_type=employment_type)

    applied_job_ids = set(
        JobApplication.objects.filter(
            candidate_id=request.session.get('customer_id')
        ).values_list('job_id', flat=True)
    )

    return render(
        request,
        'delivery/JobSeeker_home.html',
        {
            'job_list': jobs,
            'username': request.session.get('username'),
            'applied_job_ids': applied_job_ids
        }
    )

def apply_job(request, job_id):

    if request.session.get('user_type') != 'Job Seeker':
        return redirect('open_signin')

    if request.method == 'POST':

        try:
            candidate = Customer.objects.get(
                id=request.session.get('customer_id')
            )

            job = JobNotification.objects.get(id=job_id)

            application, created = JobApplication.objects.get_or_create(
                candidate=candidate,
                job=job
            )

            if created:
                return HttpResponse("Job application submitted successfully!")
            else:
                return HttpResponse("You have already applied for this job!")

        except (Customer.DoesNotExist, JobNotification.DoesNotExist):
            return HttpResponse("Invalid candidate or job!")

    return redirect('jobseeker_home')


def my_applications(request):
    if request.session.get('user_type') != 'Job Seeker':
        return redirect('open_signin')

    applications = JobApplication.objects.filter(
        candidate_id=request.session.get('customer_id')
    ).select_related('job').order_by('-applied_date')

    return render(request, 'delivery/my_applications.html', {
        'applications': applications,
        'username': request.session.get('username')
    })


def save_job(request, job_id):
    if request.session.get('user_type') != 'Job Seeker':
        return redirect('open_signin')

    if request.method != 'POST':
        return redirect('jobseeker_home')

    try:
        customer = Customer.objects.get(
            id=request.session.get('customer_id')
        )

        job = JobNotification.objects.get(id=job_id)

        SavedJob.objects.get_or_create(
            job_seeker=customer,
            job=job
        )

        return redirect('jobseeker_home')

    except Customer.DoesNotExist:
        return redirect('open_signin')

    except JobNotification.DoesNotExist:
        return HttpResponse("Job Not Found!")


def saved_jobs(request):
    if request.session.get('user_type') != 'Job Seeker':
        return redirect('open_signin')

    saved_entries = SavedJob.objects.filter(
        job_seeker_id=request.session.get('customer_id')
    ).select_related('job').order_by('-saved_date')

    return render(request, 'delivery/saved_jobs.html', {
        'saved_entries': saved_entries,
        'username': request.session.get('username')
    })


def remove_saved_job(request, saved_id):
    if request.session.get('user_type') != 'Job Seeker':
        return redirect('open_signin')

    if request.method == 'POST':
        SavedJob.objects.filter(
            id=saved_id,
            job_seeker_id=request.session.get('customer_id')
        ).delete()

    return redirect('saved_jobs')


def show_job(request):
    if request.session.get('user_type') != 'Admin':
        return redirect('open_signin')

    jobs = JobNotification.objects.all()

    return render(
        request,
        'delivery/show_job.html',
        {'job_list': jobs}
    )
def job_details(request, job_id):
    if request.session.get('user_type') != 'Job Seeker':
        return redirect('open_signin')

    try:
        job = JobNotification.objects.get(id=job_id)

        return render(
            request,
            'delivery/job_details.html',
            {'job': job}
        )

    except JobNotification.DoesNotExist:
        return HttpResponse("Job Not Found!")


def open_update_job(request, job_id):
    if request.session.get('user_type') != 'Admin':
        return redirect('open_signin')

    try:
        job = JobNotification.objects.get(id=job_id)
        return render(
            request,
            'delivery/update_job.html',
            {'job': job}
        )
    except JobNotification.DoesNotExist:
        return HttpResponse("Job Not Found.")


def update_job(request, job_id):
    if request.session.get('user_type') != 'Admin':
        return redirect('open_signin')

    try:
        job = JobNotification.objects.get(id=job_id)

        if request.method == 'POST':
            job.job_title = request.POST.get('job_title')
            job.company_name = request.POST.get('company_name')
            job.job_description = request.POST.get('job_description')
            job.job_role = request.POST.get('job_role')
            job.required_skills = request.POST.get('required_skills')
            job.experience_required = request.POST.get('experience_required')
            job.job_location = request.POST.get('job_location')
            job.employment_type = request.POST.get('employment_type')
            job.salary_package = request.POST.get('salary_package')
            job.number_of_openings = request.POST.get('number_of_openings')
            job.application_deadline = request.POST.get('application_deadline')
            job.apply_link = request.POST.get('apply_link')
            job.job_status = request.POST.get('job_status')
            job.company_logo = request.POST.get('company_logo')
            job.save()

            return HttpResponse("Job notification updated successfully!")

        else:
            return render(
                request,
                'delivery/show_job.html',
                {'job': job}
            )

    except JobNotification.DoesNotExist:
        return HttpResponse("Job Not Found.")


def delete_job(request, job_id):
    if request.session.get('user_type') != 'Admin':
        return redirect('open_signin')

    try:
        job = JobNotification.objects.get(id=job_id)
        job.delete()
        return redirect('show_job')

    except JobNotification.DoesNotExist:
        return HttpResponse("Job Not Found.")

def view_job(request, job_id):
    if request.session.get('user_type') != 'Admin':
        return redirect('open_signin')

    try:
        job = JobNotification.objects.get(id=job_id)

        applications = JobApplication.objects.filter(
            job=job
        ).select_related('candidate').order_by('-applied_date')

        return render(
            request,
            'delivery/view_job.html',
            {
                'job': job,
                'applications': applications,
                'tracks': JobTrack.objects.filter(job=job)
            }
        )

    except JobNotification.DoesNotExist:
        return HttpResponse("Job Not Found.")


def add_job_track(request, job_id):
    if request.session.get('user_type') != 'Admin':
        return redirect('open_signin')

    if request.method == 'POST':
        try:
            job = JobNotification.objects.get(id=job_id)

            track_title = request.POST.get('track_title')
            track_description = request.POST.get('track_description')
            starting_package = request.POST.get('starting_package')
            remote_friendly = request.POST.get('remote_friendly') == 'on'
            track_image = request.POST.get('track_image', '')

            JobTrack.objects.create(
                job=job,
                track_title=track_title,
                track_description=track_description,
                starting_package=starting_package,
                remote_friendly=remote_friendly,
                track_image=track_image
            )

            return redirect('view_job', job_id=job.id)

        except JobNotification.DoesNotExist:
            return HttpResponse("Job Not Found!")

    return redirect('view_job', job_id=job_id)

def edit_job_track(request, track_id):
    if request.session.get('user_type') != 'Admin':
        return redirect('open_signin')

    try:
        track = JobTrack.objects.get(id=track_id)

        if request.method == 'POST':
            track.track_title = request.POST.get('track_title')
            track.track_description = request.POST.get('track_description')
            track.starting_package = request.POST.get('starting_package')
            track.remote_friendly = request.POST.get('remote_friendly') == 'on'
            track.track_image = request.POST.get('track_image', '')

            track.save()

            return redirect('view_job', job_id=track.job.id)

        return render(request, 'delivery/edit_job_track.html', {
            'track': track
        })

    except JobTrack.DoesNotExist:
        return HttpResponse("Track Not Found!")

def delete_job_track(request, track_id):
    if request.session.get('user_type') != 'Admin':
        return redirect('open_signin')

    try:
        track = JobTrack.objects.get(id=track_id)
        job_id = track.job.id

        if request.method == 'POST':
            track.delete()
            return redirect('view_job', job_id=job_id)

        return HttpResponse("Invalid Request!")

    except JobTrack.DoesNotExist:
        return HttpResponse("Track Not Found!")