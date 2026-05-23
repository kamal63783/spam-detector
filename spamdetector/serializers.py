from rest_framework import serializers
from .models import CustomUser, UserContact, SpamContact

class CustomUserSerializer(serializers.ModelSerializer):
    class Meta:
        model=CustomUser
        fields='__all__'

class UserContactSerializer(serializers.ModelSerializer):
    class Meta:
        model=UserContact
        fields='__all__'

class SpamContactSerializer(serializers.ModelSerializer):
    class Meta:
        model=SpamContact
        fields='__all__'