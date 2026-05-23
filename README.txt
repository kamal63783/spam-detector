Steps to execute the project:

1. Begin by installing the necessary tools listed in the requirements.txt file. You can do this easily using a single command: 
pip install -r requirements.txt
or manually by defining each requirement in the following command:
pip install "requirement"

2. Ensure the file 0001_initial.py is present within the spamdetector/migrations folder. If it's missing, create it using these commands:
python manage.py makemigrations
python manage.py migrate

3. To start the development server, use the following command:
python manage.py runserver

You'll then find the server accessible at this address: http://127.0.0.1:8000/

4. If you need to manage project data, head to the admin page at http://127.0.0.1:8000/admin/ and use these credentials:
Username: kamal
Password: instahyre

5. The pre-populated data for custom users, spam contacts, and user contacts are present within the admin dashboard. You can also directly view the data in the 'Database' folder.

6. Once the server is running, you can interact with various features using these API endpoints:

Registration: http://127.0.0.1:8000/spam-detector/signup/ (POST Request)
Login: http://127.0.0.1:8000/spam-detector/login/ (POST Request)
Fetching Contacts: http://127.0.0.1:8000/spam-detector/contacts/ (GET Request)
Reporting Spam: http://127.0.0.1:8000/spam-detector/report-spam/ (POST Request)
Searching: http://127.0.0.1:8000/spam-detector/search/<query> (POST Request)
Logout: http://127.0.0.1:8000/spam-detector/logout/ (POST Request)
Deregistration: http://127.0.0.1:8000/spam-detector/deregister/ (DELETE Request)

