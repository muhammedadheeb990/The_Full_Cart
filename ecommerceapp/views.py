from django.shortcuts import render, redirect
from ecommerceapp.models import Contact,Product,Orders,OrderUpdate
from django.contrib import messages
from math import ceil
from ecommerceapp import keys
from django.conf import settings
MERCHANT_KEY=keys.MK
import json 
from django.views.decorators.csrf import csrf_exempt
from paytmchecksum import PaytmChecksum



# Create your views here.
def index(request):
    
    allProds = []
    catprods = Product.objects.values('category','id')
    print(catprods)
    cats = {item['category'] for item in catprods}
    for cat in cats:
        prod= Product.objects.filter(category=cat)
        n=len(prod)
        nSlides = n // 4 + ceil((n / 4) -(n // 4))
        allProds.append([prod, range(1, nSlides), nSlides])
    
    params= {'allProds':allProds}
    
    return render(request,"index.html", params)

def contact(request):
    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        desc = request.POST.get('desc')
        pnumber = request.POST.get('pnumber')

        Contact.objects.create(
            name=name,
            email=email,
            desc=desc,
            phonenumber=pnumber
        )

        messages.info(request, "Your message has been sent successfully")
        return redirect('/contact')

    return render(request, 'contact.html')

def about(request):
    return render(request,"about.html")

def checkout(request):
    if not request.user.is_authenticated:
        messages.warning(request, "Login & Try Again")
        return redirect('/auth/login')

    if request.method == "POST":
        items_json = request.POST.get('itemsJson', '')
        name = request.POST.get('name', '')
        amount = request.POST.get('amt')
        email = request.POST.get('email', '')
        address1 = request.POST.get('address1', '')
        address2 = request.POST.get('address2', '')
        city = request.POST.get('city', '')
        state = request.POST.get('state', '')
        zip_code = request.POST.get('zip_code', '')
        phone = request.POST.get('phone', '')

        order = Orders.objects.create(
            items_json=items_json,
            name=name,
            amount=amount,
            email=email,
            address1=address1,
            address2=address2,
            city=city,
            state=state,
            zip_code=zip_code,
            phone=phone
        )

        OrderUpdate.objects.create(
            order_id=order.order_id,
            update_desc="The order has been placed"
        )

        oid = str(order.order_id)   # ✅ SIMPLE & SAFE

        param_dict = {
            "MID": keys.MID,
            "ORDERID": str(order.order_id),
            "TXNAMOUNT": f"{float(amount):.2f}",
            "CUST_ID": email,
            "INDUSTRY_TYPE_ID": "Retail",
            "WEBSITE": "WEBSTAGING",
            "CHANNEL_ID": "WEB",
            "CALLBACK_URL": "https://overtimorous-deshawn-untraditional.ngrok-free.dev/handlerequest/",
        }

        param_dict["CHECKSUMHASH"] = PaytmChecksum.generateSignature(
            param_dict, MERCHANT_KEY
        )
        print("MID:", keys.MID)
        print("MK LEN:", len(keys.MK))
        print("PARAMS:", param_dict)


        return render(request, "paytm.html", {"param_dict": param_dict})

    return render(request, "checkout.html")




@csrf_exempt
def handlerequest(request):
    if request.method == "POST":
        response = request.POST.dict()

        print("🔔 PAYTM RESPONSE:", response)

        checksum = response.get("CHECKSUMHASH")

        # 🔴 VERY IMPORTANT
        if not checksum:
            print("❌ CHECKSUM NOT RECEIVED FROM PAYTM")
            return render(request, "paymentstatus.html", {"response": response})

        is_valid = PaytmChecksum.verifySignature(
            response, MERCHANT_KEY, checksum
        )

        if not is_valid:
            print("❌ INVALID CHECKSUM")
            return render(request, "paymentstatus.html", {"response": response})

        if response.get("RESPCODE") == "01":
            print("✅ PAYMENT SUCCESS")
        else:
            print("❌ PAYMENT FAILED:", response.get("RESPMSG"))

    return render(request, "paymentstatus.html", {"response": response})



def profile(request):
    if not request.user.is_authenticated:
        messages.warning(request,"Login & Try Again")
        return redirect('/auth/login')
    currentuser=request.user.username
    items=Orders.objects.filter(email=currentuser)
    rid=""
    for i in items:
        print(i.oid)
        # print(i.order_id)
        myid=i.oid
        rid=myid.replace("UrbanCrafters","")
        print(rid)
    status=OrderUpdate.objects.filter(order_id=int(rid))
    for j in status:
        print(j.update_desc)

   
    context ={"items":items,"status":status}
    # print(currentuser)
    return render(request,"profile.html",context)