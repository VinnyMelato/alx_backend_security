from celery import shared_task
from django.utils import timezone
from .models import RequestLog, SuspiciousIP

@shared_task
def detect_suspicious_ips():
    one_hour_ago = timezone.now() - timezone.timedelta(hours=1)
    logs = RequestLog.objects.filter(timestamp__gte=one_hour_ago)
    counts = {}
    for log in logs:
        counts[log.ip_address] = counts.get(log.ip_address, 0) + 1
    for ip, count in counts.items():
        if count > 100:
            SuspiciousIP.objects.get_or_create(ip_address=ip, reason=f"{count} requests in the last hour")
