from django.db.models import Q
from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view
from .models import CustomUser, UserContact, SpamContact
from .serializers import CustomUserSerializer, UserContactSerializer, SpamContactSerializer

logged_in_user=None

#API Endpoint for Signup
@api_view(['POST'])
def signup(request):
    global logged_in_user
    if logged_in_user:
        return Response({'error':'User Logged in'},status=status.HTTP_400_BAD_REQUEST)
    serializer = CustomUserSerializer(data=request.data)
    phone_number=request.data.get('phone_number')
    if not phone_number or not phone_number.isdigit() or len(phone_number)<10:
        return Response({'error':'Invalid Phone Number'},status=status.HTTP_400_BAD_REQUEST)
    if serializer.is_valid():
        serializer.save()
        response= serializer.data
        required_fields = ['phone_number', 'name', 'password']
        missing_fields = [field for field in required_fields if field not in response]
        if missing_fields:
            return Response({'error': f'Missing fields: {", ".join(missing_fields)}'}, status=status.HTTP_400_BAD_REQUEST)
        return Response(response, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#API Endpoint for login
@api_view(['POST'])
def login(request):
    global logged_in_user
    if logged_in_user:
        return Response({'error':'User already logged in'},status=status.HTTP_400_BAD_REQUEST)
    phone_number = request.data.get('phone_number')
    password = request.data.get('password')

    if not phone_number or not password:
        return Response({'error':'Missing Phone number or Password'},status=status.HTTP_400_BAD_REQUEST)
    
    if not phone_number.isdigit() or len(phone_number)<10:
        return Response({'error':'Invalid Phone Number'},status=status.HTTP_400_BAD_REQUEST)

    user = CustomUser.objects.filter(phone_number=phone_number).first()
    if user:
        if password==user.password:
            logged_in_user=user
            return Response({'message': 'Login successful'}, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Invalid password'}, status=status.HTTP_401_UNAUTHORIZED)
    else:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
    
#API Endpoint for fetching Contacts and Registered Users(Global Database)
@api_view(['GET'])
def contacts(request):
    global logged_in_user
    if logged_in_user:
        user_contacts = UserContact.objects.filter(user=logged_in_user)
        registered_users = CustomUser.objects.exclude(id=logged_in_user.id)
        all_contacts = []

        for user in user_contacts:
            user_contact_data={'phone_number': user.phone_number, 'name': user.name}
            all_contacts.append(user_contact_data)

        for user in registered_users:
            registered_user_data = {'phone_number': user.phone_number, 'name': user.name}
            all_contacts.append(registered_user_data)

        return Response(all_contacts)
    else:
        return Response({'error': 'Login Required'}, status=status.HTTP_401_UNAUTHORIZED)

#API Endpoint for reporting spam numbers
@api_view(['POST'])
def report_spam(request):
    global logged_in_user
    if logged_in_user:
        phone_number = request.data.get('phone_number')
        if phone_number:
            if not phone_number.isdigit() or len(phone_number)<10 or phone_number==logged_in_user.phone_number:
                return Response({'error':'Invalid Phone Number'},status=status.HTTP_400_BAD_REQUEST)
            spam_contact, created = SpamContact.objects.get_or_create(phone_number=phone_number,defaults={'is_spam': True})
            if created:
                serializer = SpamContactSerializer(spam_contact)
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            else:
                return Response({'message': f'Phone number {phone_number} is already reported as spam'}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'error': 'Phone number is required'}, status=status.HTTP_400_BAD_REQUEST)
    else:
         return Response({'error': 'Login Required'}, status=status.HTTP_401_UNAUTHORIZED)

#API Endpoint for Search
@api_view(['GET'])
def search(request, query):
    global logged_in_user
    if not logged_in_user:
        return Response({'error': 'Login Required'}, status=status.HTTP_401_UNAUTHORIZED)

    user = CustomUser.objects.filter(id=logged_in_user.id).first()
    if not user:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

    search_results = []

    if query.isdigit() and len(query) >= 10:
        registered_user = CustomUser.objects.filter(phone_number=query).first()
        if registered_user:
            contact_data = {'user': None, 'phone_number': registered_user.phone_number, 'name': registered_user.name, 'email': None, 'is_spam': None}
            if UserContact.objects.filter(user=user, phone_number=registered_user.phone_number).exists():
                contact_data['email'] = registered_user.email

            spam_contact = SpamContact.objects.filter(phone_number=query).first()
            if spam_contact:
                contact_data['is_spam'] = spam_contact.is_spam

            search_results.append(contact_data)
        else:
            contacts = UserContact.objects.filter(Q(user=user, phone_number__icontains=query) | Q(phone_number__icontains=query, user__isnull=True))
            for contact in contacts:
                contact_data = {'user': None, 'phone_number': contact.phone_number, 'name': contact.name, 'email': None, 'is_spam': None}
                if UserContact.objects.filter(user=user, phone_number=contact.phone_number).exists():
                    contact_data['email'] = contact.email

                spam_contact = SpamContact.objects.filter(phone_number=contact.phone_number).first()
                if spam_contact:
                    contact_data['is_spam'] = spam_contact.is_spam

                search_results.append(contact_data)
    else:
        contacts = UserContact.objects.filter(Q(user=user, name__icontains=query) | Q(name__icontains=query, user__isnull=True))
        registered_users = CustomUser.objects.exclude(id=logged_in_user.id).filter(name__icontains=query)

        for contact in contacts:
            contact_data = {'user': None, 'phone_number': contact.phone_number, 'name': contact.name, 'email': None, 'is_spam': None}
            if UserContact.objects.filter(user=user, phone_number=contact.phone_number).exists():
                contact_data['email'] = contact.email

            spam_contact = SpamContact.objects.filter(phone_number=contact.phone_number).first()
            if spam_contact:
                contact_data['is_spam'] = spam_contact.is_spam

            search_results.append(contact_data)

        for registered_user in registered_users:
            contact_data = {'user': None, 'phone_number': registered_user.phone_number, 'name': registered_user.name, 'email': None, 'is_spam': None}
            if UserContact.objects.filter(user=user, phone_number=registered_user.phone_number).exists():
                contact_data['email'] = registered_user.email

            spam_contact = SpamContact.objects.filter(phone_number=registered_user.phone_number).first()
            if spam_contact:
                contact_data['is_spam'] = spam_contact.is_spam

            search_results.append(contact_data)

    serializer = UserContactSerializer(search_results, many=True)
    return Response(serializer.data)


#API Endpoint for logout
@api_view(['POST'])
def logout(request):
    global logged_in_user
    if logged_in_user:
        logged_in_user=None
        return Response({'message':'Logged Out Successfully'},status=status.HTTP_200_OK)
    else:
        return Response({'error':'Login Required'},status=status.HTTP_401_UNAUTHORIZED)

#API Endpoint for User De-registering
@api_view(['DELETE'])
def deregister(request):
    global logged_in_user
    phone_number=request.data.get('phone_number')
    if not logged_in_user:
        return Response({'error':'Login Required'},status=status.HTTP_401_UNAUTHORIZED)
    
    if logged_in_user.phone_number!=phone_number or not phone_number.isdigit() or len(phone_number)<10:
        return Response({'error':'Invalid Phone Number'},status=status.HTTP_400_BAD_REQUEST)
    try:
        user=CustomUser.objects.get(phone_number=phone_number)
        user.delete()
        logged_in_user=None
        return Response({'message':'User Deregistered Successfully'})
    except CustomUser.DoesNotExist:
        return Response({'error':'User does not exist'},status=status.HTTP_404_NOT_FOUND)