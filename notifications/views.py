from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import (
    render,
    get_object_or_404,
    redirect,
)
from django.views.decorators.http import require_POST

from .models import Notification


@login_required
def notification_list(request):

    notifications = Notification.objects.filter(
        recipient=request.user
    ).order_by('-created_at')

    unread_count = notifications.filter(
        is_read=False
    ).count()

    return render(
        request,
        'notifications/notification_list.html',
        {
            'notifications': notifications,
            'unread_count': unread_count,
        }
    )


@login_required
@require_POST
def mark_as_read(request, notification_id):

    notification = get_object_or_404(
        Notification,
        id=notification_id,
        recipient=request.user
    )

    notification.is_read = True
    notification.save(update_fields=['is_read'])

    return redirect('notifications:list')

@login_required
@require_POST
def mark_all_as_read(request):

    Notification.objects.filter(
        recipient=request.user,
        is_read=False
    ).update(is_read=True)

    return redirect('notifications:list')


@login_required
def unread_notification_count(request):
    count = Notification.objects.filter(
        recipient=request.user,
        is_read=False
    ).count()

    return JsonResponse({
        'unread_count': count
    })


@login_required
def latest_notifications(request):
    notifications = Notification.objects.filter(
        recipient=request.user
    ).order_by('-created_at')[:5]

    data = [
        {
            'message': notification.message,
            'is_read': notification.is_read,
            'created_at': notification.created_at.strftime(
                '%d %b %Y, %I:%M %p'
            ),
        }
        for notification in notifications
    ]

    return JsonResponse({
        'notifications': data
    })
