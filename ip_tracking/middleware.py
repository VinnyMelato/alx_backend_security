from django.contrib.gis.geoip2 import GeoIP2
from django.core.cache import cache
from ipware import get_client_ip
from django.http import HttpResponseForbidden
from .models import RequestLog, BlockedIP

class IPLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.geo = GeoIP2()  # uses settings.GEOIP_PATH

    def __call__(self, request):
        ip, _ = get_client_ip(request)

        if ip and BlockedIP.objects.filter(ip_address=ip).exists():
            return HttpResponseForbidden("Your IP has been blocked.")

        if ip:
            try:
                geo_data = cache.get(ip)
                if not geo_data:
                    city = country = None
                    try:
                        city = self.geo.city(ip)['city']
                        country = self.geo.city(ip)['country_name']
                    except Exception:
                        pass
                    geo_data = {'country': country, 'city': city}
                    cache.set(ip, geo_data, 24*60*60)

                RequestLog.objects.create(
                    ip_address=ip,
                    path=request.path,
                    country=geo_data['country'],
                    city=geo_data['city']
                )
            except Exception as e:
                print(f"IP logging error: {e}")

        return self.get_response(request)
