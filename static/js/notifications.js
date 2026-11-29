
document.addEventListener('DOMContentLoaded', function () {

    const toggle = document.getElementById('notification-toggle');
    const dropdown = document.getElementById('notification-dropdown');
    const notificationList = document.getElementById('notification-list');
    const countElement = document.getElementById('notification-count');

    if (!toggle || !dropdown || !notificationList) {
        console.error('Notification dropdown elements not found.');
        return;
    }

    // Open and close dropdown
   let notificationRefreshInterval = null;

    toggle.addEventListener('click', function () {
        const isHidden = dropdown.style.display === 'none';

        dropdown.style.display = isHidden ? 'block' : 'none';

        toggle.setAttribute('aria-expanded', isHidden ? 'true' : 'false');

        if (isHidden) {
            loadLatestNotifications();

            notificationRefreshInterval = setInterval(() => {
                loadLatestNotifications();
            }, 15000);

        } else {
            clearInterval(notificationRefreshInterval);
            notificationRefreshInterval = null;
        }
    });
    // Close dropdown when clicking outside
    document.addEventListener('click', function (event) {
        if (
            !toggle.contains(event.target) &&
            !dropdown.contains(event.target)
        ) {
            dropdown.style.display = 'none';
            toggle.setAttribute('aria-expanded', 'false');
            clearInterval(notificationRefreshInterval);
            notificationRefreshInterval = null;
        }
    });


    // Close dropdown when pressing Escape
    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape') {
            dropdown.style.display = 'none';
            toggle.setAttribute('aria-expanded', 'false');
        }
    });

    // Load latest five notifications
    let lastNotificationFetch = 0;
    function loadLatestNotifications() {
        const now = Date.now();

        if (now - lastNotificationFetch < 10000) {
            return;
        }

        lastNotificationFetch = now;

        notificationList.innerHTML = '<p>Loading notifications...</p>';
        fetch('/notifications/latest/')
            .then(response => {
                if (!response.ok) {
                    throw new Error('Unable to fetch notifications');
                }
                return response.json();
            })
            .then(data => {
                notificationList.innerHTML = '';

                if (data.notifications.length === 0) {
                    notificationList.textContent = 'No notifications yet.';
                    return;
                }

                data.notifications.forEach(notification => {
                    const item = document.createElement('div');
                    item.className = notification.is_read
                        ? 'dropdown-item read'
                        : 'dropdown-item unread';

                    const message = document.createElement('p');
                    message.textContent = notification.message;

                    const date = document.createElement('small');
                    date.textContent = notification.created_at;

                    item.appendChild(message);
                    item.appendChild(date);
                    notificationList.appendChild(item);
                });
            })
           .catch(error => {
                console.error('Notification loading error:', error);

                notificationList.innerHTML = '';

                const errorMessage = document.createElement('p');
                errorMessage.textContent =
                    'Unable to load notifications. Please try again.';

                notificationList.appendChild(errorMessage);
                const retryButton = document.createElement('button');

                retryButton.textContent = 'Try Again';

                retryButton.addEventListener('click', function () {
                    lastNotificationFetch = 0;
                    loadLatestNotifications();
                });

                notificationList.appendChild(retryButton);
            });
    }

    // Update unread count
    function updateNotificationCount() {
        fetch('/notifications/unread-count/')
            .then(response => response.json())
            .then(data => {
                if (countElement) {
                    countElement.textContent = data.unread_count;
                    countElement.style.display =
                        data.unread_count > 0 ? 'inline-block' : 'none';
                }
            })
            .catch(error => console.error(error));
    }

    updateNotificationCount();
    setInterval(updateNotificationCount, 15000);

});
