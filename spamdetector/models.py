from django.db import models
from django.contrib.auth.models import AbstractBaseUser,BaseUserManager, PermissionsMixin

#Class for creating user instances using Django Built-in Class
class CustomUserManager(BaseUserManager):
    def create_user(self, phone_number, name, email=None, password=None):
        user=self.model(
            phone_number=phone_number,
            name=name,
            email=email,
            )
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, name, phone_number, email=None, password=None):
        user=self.create_user(phone_number=phone_number, password=password)
        user.is_staff=True
        user.is_superuser=True
        user.save(using=self._db)
        return user

#Defining User Instance using Django Built-In Classes
class CustomUser(AbstractBaseUser, PermissionsMixin):
    email=models.EmailField(blank=True, null=True)
    name=models.CharField(max_length=100)
    phone_number=models.CharField(max_length=15, unique=True, blank=False, null=False)
    password=models.CharField(max_length=20,blank=False,null=False)
    is_admin=models.BooleanField(default=False)
    is_staff=models.BooleanField(default=False)

    objects=CustomUserManager()

    USERNAME_FIELD='phone_number'
    REQUIRED_FIELDS=['name', 'password']

    groups = models.ManyToManyField('auth.Group', related_name='custom_user_set', blank=True, help_text='')
    user_permissions = models.ManyToManyField('auth.Permission', related_name='custom_user_set', blank=True, help_text='')


    def __str__(self):
        return self.phone_number

#Class for assigning CustomUser as a foreign key for fetching contacts associated with the user
class UserContact(models.Model):
    user=models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='contacts')
    name=models.CharField(max_length=100)
    phone_number=models.CharField(max_length=15)
    email=models.EmailField(blank=True, null=True)
    is_spam=models.BooleanField(default=False)

    def __str__(self):
        return f'{self.user.phone_number} : {self.phone_number}'

#Class for registering a spam contact
class SpamContact(models.Model):

    phone_number=models.CharField(max_length=15)
    is_spam=models.BooleanField(default=True)

    def __str__(self):
        return self.phone_number