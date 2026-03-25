from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.views.generic import View
from django.contrib import messages
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from .utils import generate_token
from django.utils.encoding import force_bytes, force_str
from django.core.mail import EmailMessage
from django.conf import settings
from django.contrib.auth import authenticate,login,logout


def signup(request):
    if request.method == "POST":
        user_email = request.POST['email']
        password = request.POST['pass1']
        confirm_password = request.POST['pass2']

        if password != confirm_password:
            messages.warning(request, "Passwords do not match")
            return render(request, 'signup.html')

        if User.objects.filter(username=user_email).exists():
            messages.warning(request, "Email already registered")
            return render(request, 'signup.html')

        user = User.objects.create_user(
            username=user_email,
            email=user_email,
            password=password
        )
        user.is_active = False
        user.save()

        email_subject = "Activate Your Account"
        email_body = render_to_string('activate.html', {
            'user': user,
            'domain': '127.0.0.1:8000',
            'uid': urlsafe_base64_encode(force_bytes(user.pk)),
            'token': generate_token.make_token(user)
        })

        email_message = EmailMessage(
            email_subject,
            email_body,
            settings.EMAIL_HOST_USER,
            [user_email]
        )
        email_message.send()

        messages.success(
            request,
            "Check your email and activate your account"
        )
        return redirect('/auth/login/')

    return render(request, "signup.html")



class ActivateAccountView(View):
    def get(self, request, uidb64, token):
        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=uid)
        except (TypeError, ValueError, User.DoesNotExist):
            user = None

        if user and generate_token.check_token(user, token):
            user.is_active = True
            user.save()
            messages.success(request, "Account activated successfully")
            return redirect('/auth/login/')

        return render(request, 'auth/activatefail.html')



def handlelogin(request):
    if request.method=="POST":
        
        username=request.POST['email']
        userpassword=request.POST['pass1']
        myuser=authenticate(username=username,password=userpassword)
        
        if myuser is not None:
            login(request,myuser)
            messages.success(request,"login Success")
            return redirect("/")
        
        else:
            messages.error(request,"Invalid Credentials")
            return redirect('/auth/login')
        
    return render(request,"login.html")




def handlelogout(request):
    logout(request)
    messages.info(request,"Logout Success")
    return redirect('/auth/login')