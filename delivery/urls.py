from django.urls import path
from . import views

urlpatterns = [
    path('', views.index),
    path('open_signup', views.open_signup, name="open_signup"),
    path('signup', views.signup, name="signup"),
    path('open_signin', views.open_signin, name="open_signin"),
    path('signin', views.signin, name="signin"),
    path('signout', views.signout, name="signout"),

    #admin urls
    path('admin_home', views.admin_home, name="admin_home"),
    path('jobseeker_home', views.JobSeeker_home, name="jobseeker_home"),
    path('apply_job/<int:job_id>', views.apply_job, name='apply_job'),
    path('my_applications', views.my_applications, name='my_applications'),
    path('save_job/<int:job_id>', views.save_job, name='save_job'),
    path('saved_jobs', views.saved_jobs, name='saved_jobs'),
    path('remove_saved_job/<int:saved_id>', views.remove_saved_job, name='remove_saved_job'),
    path('open_add_job', views.open_add_job, name="open_add_job"),
    path('add_job', views.add_job, name="add_job"),
    path('show_job', views.show_job, name="show_job"),
    path('job_details/<int:job_id>', views.job_details, name='job_details'),
    path('view_applications', views.view_applications, name="view_applications"),
    path('update_application_status/<int:application_id>', views.update_application_status, name='update_application_status'),
    path('open_update_job/<int:job_id>', views.open_update_job, name="open_update_job"),
    path('update_job/<int:job_id>', views.update_job, name="update_job"),
    path('delete_job/<int:job_id>', views.delete_job, name="delete_job"),
    path('view_job/<int:job_id>', views.view_job, name="view_job"),
    path('add_job_track/<int:job_id>', views.add_job_track, name="add_job_track"),
    path('edit_job_track/<int:track_id>', views.edit_job_track, name='edit_job_track'),
    path('delete_job_track/<int:track_id>', views.delete_job_track, name='delete_job_track'),
 
]
