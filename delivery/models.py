from django.db import models

# Create your models here.
class Customer(models.Model):
    USER_TYPE_CHOICES = (
        ('Admin', 'Admin'),
        ('Job Seeker', 'Job Seeker'),
    )

    username = models.CharField(max_length=20)
    password = models.CharField(max_length=20)
    email = models.CharField(max_length=20)
    phone = models.CharField(max_length=15)
    address = models.CharField(max_length=50)

    user_type = models.CharField(
        max_length=20,
        choices=USER_TYPE_CHOICES,
        default='Job Seeker'
    )

class JobNotification(models.Model):
    EMPLOYMENT_TYPES = (
        ('Full-Time', 'Full-Time'),
        ('Part-Time', 'Part-Time'),
        ('Internship', 'Internship'),
    )
    STATUS_CHOICES = (
        ('Active', 'Active'),
        ('Closed', 'Closed'),
    )


    job_title = models.CharField(max_length=200)
    company_name = models.CharField(max_length=200)
    job_description = models.TextField()
    job_role = models.CharField(max_length=150)
    required_skills = models.CharField(max_length=300)
    experience_required = models.CharField(max_length=100)
    job_location = models.CharField(max_length=150)
    employment_type = models.CharField(max_length=50, choices=EMPLOYMENT_TYPES, default='Full-Time')
    salary_package = models.CharField(max_length=100)
    number_of_openings = models.PositiveIntegerField(default=1)
    application_deadline = models.DateField(null=True, blank=True)
    apply_link = models.URLField(max_length=500, blank=True, default='')
    posted_date = models.DateTimeField(auto_now_add=True)
    job_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Active')
    company_logo = models.URLField(max_length=500, blank=True, default='https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=400&q=80')
    posted_by = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True, related_name='posted_jobs')


class JobTrack(models.Model):
    job = models.ForeignKey(
        JobNotification,
        on_delete=models.CASCADE,
        related_name='team_tracks'
    )

    track_title = models.CharField(max_length=200)
    track_description = models.TextField()
    starting_package = models.CharField(max_length=100)
    remote_friendly = models.BooleanField(default=False)
    track_image = models.URLField(max_length=500, blank=True)

    def __str__(self):
        return self.track_title

# Model alias
Job = JobNotification


class JobApplication(models.Model):

    APPLICATION_STATUS = (
        ('Pending', 'Pending'),
        ('Shortlisted', 'Shortlisted'),
        ('Rejected', 'Rejected'),
        ('Selected', 'Selected'),
    )

    candidate = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='applications'
    )

    job = models.ForeignKey(
        JobNotification,
        on_delete=models.CASCADE,
        related_name='applications'
    )

    resume = models.FileField(
        upload_to='resumes/',
        blank=True,
        null=True
    )

    cover_letter = models.TextField(blank=True)

    applied_date = models.DateTimeField(auto_now_add=True)

    application_status = models.CharField(
        max_length=20,
        choices=APPLICATION_STATUS,
        default='Pending'
    )

    def __str__(self):
        return self.candidate.username + " - " + self.job.job_title

class SavedJob(models.Model):
    job_seeker = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='saved_jobs'
    )

    job = models.ForeignKey(
        JobNotification,
        on_delete=models.CASCADE,
        related_name='saved_by_users'
    )

    saved_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.job_seeker.username + " - " + self.job.job_title