from ratelimit.decorators import ratelimit
from django.http import HttpResponse

@ratelimit(key='ip', rate='5/m', block=True)
def login_view(request):
    return HttpResponse("Login page")
