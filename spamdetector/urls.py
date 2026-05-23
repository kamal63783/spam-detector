from django.urls import path
from . import views

urlpatterns = [
    path('signup/', views.signup, name='signup'),
    path('login/', views.login, name='login'),
    path('report-spam/', views.report_spam, name='mark-spam'),
    path('search/<str:query>', views.search, name='search'),
    path('contacts/', views.contacts, name='common-contacts'),
    path('logout/', views.logout, name='logout'),
    path('deregister/', views.deregister, name='deregister')
]