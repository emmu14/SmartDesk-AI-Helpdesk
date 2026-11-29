import uuid
from datetime import timedelta

from django.conf import settings
from django.db import connection
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from accounts.models import User

from .models import (
    Ticket,
    AuditLog,
    TicketHistory,
)
from .utils import assign_ticket


@override_settings(
    STORAGES={
        **settings.STORAGES,
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        },
    }
)
class AdminDashboardTests(TestCase):

    def test_admin_dashboard_requires_login(self):
        response = self.client.get(
            reverse('tickets:admin_dashboard')
        )

        self.assertEqual(response.status_code, 302)

    def test_employee_cannot_access_admin_dashboard(self):
        from django.contrib.auth import get_user_model

        User = get_user_model()

        employee = User.objects.create_user(
            username='testemployee',
            password='testpass123',
            role='employee'
        )

        self.client.login(
            username='testemployee',
            password='testpass123'
        )

        response = self.client.get(
            reverse('tickets:admin_dashboard')
        )

        self.assertEqual(response.status_code, 403)

    def test_admin_can_access_admin_dashboard(self):
        from django.contrib.auth import get_user_model

        User = get_user_model()

        admin = User.objects.create_user(
            username='testadmin',
            password='testpass123',
            role='admin'
        )

        self.client.login(
            username='testadmin',
            password='testpass123'
        )

        response = self.client.get(
            reverse('tickets:admin_dashboard')
        )

        self.assertEqual(response.status_code, 200)

    def test_employee_cannot_access_agent_dashboard(self):
        from django.contrib.auth import get_user_model

        User = get_user_model()

        employee = User.objects.create_user(
            username='agent_test_employee',
            password='testpass123',
            role='employee'
        )

        self.client.login(
            username='agent_test_employee',
            password='testpass123'
        )

        response = self.client.get(
            reverse('tickets:agent_dashboard')
        )

        self.assertEqual(response.status_code, 403)

    def test_agent_can_access_agent_dashboard(self):
        from django.contrib.auth import get_user_model

        User = get_user_model()

        agent = User.objects.create_user(
            username='test_agent',
            password='testpass123',
            role='agent'
        )

        self.client.login(
            username='test_agent',
            password='testpass123'
        )

        response = self.client.get(
            reverse('tickets:agent_dashboard')
        )

        self.assertEqual(response.status_code, 200)

    def test_employee_sees_only_own_tickets(self):
        from django.contrib.auth import get_user_model


        User = get_user_model()

        employee1 = User.objects.create_user(
            username='employee_one',
            password='testpass123',
            role='employee'
        )

        employee2 = User.objects.create_user(
            username='employee_two',
            password='testpass123',
            role='employee'
        )


        Ticket.objects.create(
            title='Employee One Ticket',
            description='This is employee one ticket',
            requester=employee1
        )

        Ticket.objects.create(
            title='Employee Two Ticket',
            description='This is employee two ticket',
            requester=employee2
        )

        self.client.login(
            username='employee_one',
            password='testpass123'
        )

        response = self.client.get(
            reverse('tickets:dashboard')
        )

        self.assertEqual(response.status_code, 200)

        visible_tickets = response.context['tickets']

        self.assertEqual(visible_tickets.count(), 1)

        self.assertEqual(
            visible_tickets.first().title,
            'Employee One Ticket'
        )

        self.assertEqual(
            visible_tickets.first().requester,
            employee1
        )






class TicketModelTest(TestCase):

    def test_ticket_model_exists(self):
        self.assertIsNotNone(Ticket)

class TicketCreationTests(TestCase):

    def test_create_ticket_requires_login(self):

        response = self.client.get(
            reverse('tickets:create_ticket')
        )

        self.assertEqual(response.status_code, 302)

    def test_employee_can_access_create_ticket(self):

            from django.contrib.auth import get_user_model

            User = get_user_model()

            User.objects.create_user(
                username='ticket_test_employee',
                password='testpass123',
                role='employee'
            )

            self.client.login(
                username='ticket_test_employee',
                password='testpass123'
            )

            response = self.client.get(
                reverse('tickets:create_ticket')
            )

            self.assertEqual(response.status_code, 200)


    def test_employee_can_create_ticket(self):




        from django.contrib.auth import get_user_model
        User = get_user_model()

        employee = User.objects.create_user(
            username='ticket_creator',
            password='testpass123',
            role='employee'
        )

        self.client.login(
            username='ticket_creator',
            password='testpass123'
        )

        response = self.client.post(
            reverse('tickets:create_ticket'),
            {
                'title': 'Test laptop issue',
                'description': 'My laptop screen is not working',
                'impact': 'high',
                'urgency': 'medium',
                'submission_token': str(uuid.uuid4()),
            }
        )

        self.assertEqual(response.status_code, 302)

        created_ticket = Ticket.objects.get(requester=employee)

        self.assertEqual(created_ticket.title, 'Test laptop issue')

        self.assertEqual(
            created_ticket.description,
            'My laptop screen is not working'
        )

        self.assertEqual(created_ticket.impact, 'high')
        self.assertEqual(created_ticket.urgency, 'medium')
        self.assertEqual(created_ticket.requester, employee)


    def test_duplicate_submission_does_not_create_second_ticket(self):


        from django.contrib.auth import get_user_model


        User = get_user_model()

        employee = User.objects.create_user(
            username='duplicate_test_employee',
            password='testpass123',
            role='employee'
        )

        self.client.login(
            username='duplicate_test_employee',
            password='testpass123'
        )

        token = str(uuid.uuid4())

        ticket_data = {
            'title': 'Duplicate submission test',
            'description': 'Testing duplicate ticket prevention',
            'impact': 'medium',
            'urgency': 'high',
            'submission_token': token,
        }

                # First submission: create the ticket
        self.client.post(
            reverse('tickets:create_ticket'),
            ticket_data
        )

        # Second submission: attempt duplicate creation
        response = self.client.post(
            reverse('tickets:create_ticket'),
            ticket_data,
            follow=True
        )

        self.assertEqual(response.redirect_chain[0][1], 302)

        self.assertContains(
            response,
            'already been processed'
        )

        self.assertEqual(
            Ticket.objects.filter(requester=employee).count(),
            1
        )

    def test_invalid_ticket_is_not_created(self):

        from django.contrib.auth import get_user_model


        User = get_user_model()

        User.objects.create_user(
            username='invalid_ticket_employee',
            password='testpass123',
            role='employee'
        )

        self.client.login(
            username='invalid_ticket_employee',
            password='testpass123'
        )

        response = self.client.post(
            reverse('tickets:create_ticket'),
            {
                'title': '',
                'description': '',
                'impact': 'high',
                'urgency': 'medium',
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Ticket.objects.count(), 0)
    def test_ticket_creation_creates_only_one_assignment_audit_log(self):


        from django.contrib.auth import get_user_model


        User = get_user_model()

        employee = User.objects.create_user(
            username='audit_test_employee',
            password='testpass123',
            role='employee'
        )

        User.objects.create_user(
            username='audit_test_agent',
            password='testpass123',
            role='agent'
        )

        self.client.login(
            username='audit_test_employee',
            password='testpass123'
        )

        self.client.post(
            reverse('tickets:create_ticket'),
            {
                'title': 'Audit integration test',
                'description': 'Testing automatic assignment audit logs',
                'impact': 'high',
                'urgency': 'medium',
                'submission_token': str(uuid.uuid4()),
            }
        )

        ticket = Ticket.objects.get(requester=employee)

        audit_count = AuditLog.objects.filter(
            ticket=ticket,
            action='Ticket Automatically Assigned'
        ).count()

        self.assertEqual(audit_count, 1)
        self.assertIsNotNone(ticket.assigned_agent)


    def test_ticket_creation_creates_only_one_assignment_history(self):


        from django.contrib.auth import get_user_model


        User = get_user_model()

        employee = User.objects.create_user(
            username='history_test_employee',
            password='testpass123',
            role='employee'
        )

        User.objects.create_user(
            username='history_test_agent',
            password='testpass123',
            role='agent'
        )

        self.client.login(
            username='history_test_employee',
            password='testpass123'
        )

        self.client.post(
            reverse('tickets:create_ticket'),
            {
                'title': 'History integration test',
                'description': 'Testing assignment history',
                'impact': 'high',
                'urgency': 'medium',
                'submission_token': str(uuid.uuid4()),
            }
        )

        ticket = Ticket.objects.get(requester=employee)

        history_count = TicketHistory.objects.filter(
            ticket=ticket,
            action='Agent Assigned'
        ).count()

        self.assertEqual(history_count, 1)


class AgentAssignmentTests(TestCase):

    def setUp(self):

        self.agent1 = User.objects.create_user(
            username='agent1',
            password='test123',
            role='agent'
        )

        self.agent2 = User.objects.create_user(
            username='agent2',
            password='test123',
            role='agent'
        )

    def test_assigns_ticket_when_agents_have_equal_workload(self):

        ticket = Ticket.objects.create(
            title='New network issue',
            description='Internet is not working',
            requester=self.agent1,
            assigned_agent=None
        )

        selected_agent = assign_ticket(ticket)

        self.assertEqual(selected_agent, self.agent1)
        self.assertEqual(ticket.assigned_agent, self.agent1)
        self.assertEqual(ticket.status, 'assigned')



    def test_assigns_ticket_to_least_loaded_agent(self):

            Ticket.objects.create(
                title='Existing ticket 1',
                description='Hardware problem',
                requester=self.agent1,
                assigned_agent=self.agent1
            )

            Ticket.objects.create(
                title='Existing ticket 2',
                description='Software problem',
                requester=self.agent1,
                assigned_agent=self.agent1
            )

            new_ticket = Ticket.objects.create(
                title='New ticket',
                description='Network problem',
                requester=self.agent2
            )

            selected_agent = assign_ticket(new_ticket)

            self.assertEqual(selected_agent, self.agent2)



    def test_resolved_tickets_are_excluded_from_workload(self):

        Ticket.objects.create(
            title='Resolved ticket',
            description='Old hardware issue',
            requester=self.agent1,
            assigned_agent=self.agent1,
            status='resolved'
        )

        new_ticket = Ticket.objects.create(
            title='New ticket',
            description='Network issue',
            requester=self.agent2
        )

        selected_agent = assign_ticket(new_ticket)

        self.assertEqual(selected_agent, self.agent1)



    def test_closed_tickets_are_excluded_from_workload(self):

        Ticket.objects.create(
            title='Closed ticket',
            description='Old software issue',
            requester=self.agent1,
            assigned_agent=self.agent1,
            status='closed'
        )

        Ticket.objects.create(
            title='Active ticket',
            description='Hardware issue',
            requester=self.agent2,
            assigned_agent=self.agent2,
            status='assigned'
        )

        new_ticket = Ticket.objects.create(
            title='New ticket',
            description='Network issue',
            requester=self.agent2
        )

        selected_agent = assign_ticket(new_ticket)

        self.assertEqual(selected_agent, self.agent1)



    def test_returns_none_when_no_active_agents(self):

                User.objects.filter(
                    role='agent'
                ).update(is_active=False)

                ticket = Ticket.objects.create(
                    title='Unassigned ticket',
                    description='Cannot access network',
                    requester=self.agent1
                )

                selected_agent = assign_ticket(ticket)

                self.assertIsNone(selected_agent)
                self.assertIsNone(ticket.assigned_agent)


    def test_selects_agent_with_oldest_assignment_time(self):




        now = timezone.now()

        User.objects.filter(pk=self.agent1.pk).update(
            last_assigned_at=now - timedelta(hours=5)
        )

        User.objects.filter(pk=self.agent2.pk).update(
            last_assigned_at=now - timedelta(hours=1)
        )

        new_ticket = Ticket.objects.create(
            title='Fair assignment test',
            description='Testing agent fairness',
            requester=self.agent1
        )

        selected_agent = assign_ticket(new_ticket)

        self.assertEqual(selected_agent, self.agent1)

    def test_updates_agent_last_assigned_at(self):

        ticket = Ticket.objects.create(
            title='Timestamp test',
            description='Testing assignment timestamp',
            requester=self.agent1
        )

        self.assertIsNone(self.agent1.last_assigned_at)

        assign_ticket(ticket)

        self.agent1.refresh_from_db()

        self.assertIsNotNone(self.agent1.last_assigned_at)


    def test_assignment_creates_only_one_audit_log(self):

        ticket = Ticket.objects.create(
            title='Audit test',
            description='Testing audit logs',
            requester=self.agent1
        )

        assign_ticket(ticket)

        audit_count = AuditLog.objects.filter(
            ticket=ticket,
            action='Ticket Automatically Assigned'
        ).count()

        self.assertEqual(audit_count, 1)


    def test_assignment_creates_ticket_history(self):

        ticket = Ticket.objects.create(
            title='History test',
            description='Testing assignment history',
            requester=self.agent1
        )

        assign_ticket(ticket)

        history = TicketHistory.objects.filter(
            ticket=ticket,
            action='Agent Assigned'
        ).first()

        self.assertIsNotNone(history)
        self.assertIsNone(history.user)
        self.assertIn(
            'Ticket automatically assigned',
            history.details
        )


    def test_agent_assignment_uses_optimized_agent_query(self):

        ticket = Ticket.objects.create(
            title='Query optimization test',
            description='Testing database query count',
            requester=self.agent1
        )

        with CaptureQueriesContext(connection) as context:
            assign_ticket(ticket)

        agent_queries = [
            query for query in context.captured_queries
            if 'accounts_user' in query['sql'].lower()
            and 'count(' in query['sql'].lower()
        ]

        self.assertEqual(
            len(agent_queries),
            1,
            f'Expected one agent-fetch query, got {len(agent_queries)}'
        )
class TicketDetailTests(TestCase):

    def setUp(self):
        self.requester = User.objects.create_user(
            username='ticket_owner',
            password='testpass123',
            role='employee'
        )

        self.other_employee = User.objects.create_user(
            username='other_employee',
            password='testpass123',
            role='employee'
        )

        self.ticket = Ticket.objects.create(
            title='Private ticket',
            description='This is a private ticket',
            requester=self.requester
        )

    def test_other_employee_cannot_view_ticket(self):

        self.client.login(
            username='other_employee',
            password='testpass123'
        )

        response = self.client.get(
            reverse(
                'tickets:ticket_detail',
                args=[self.ticket.id]
            )
        )

        self.assertEqual(response.status_code, 403)


    def test_requester_can_view_own_ticket(self):

        self.client.login(
            username='ticket_owner',
            password='testpass123'
        )

        response = self.client.get(
            reverse(
                'tickets:ticket_detail',
                args=[self.ticket.id]
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_assigned_agent_can_view_ticket(self):

        agent = User.objects.create_user(
            username='assigned_agent',
            password='testpass123',
            role='agent'
        )

        self.ticket.assigned_agent = agent
        self.ticket.save()

        self.client.login(
            username='assigned_agent',
            password='testpass123'
        )

        response = self.client.get(
            reverse(
                'tickets:ticket_detail',
                args=[self.ticket.id]
            )
        )

        self.assertEqual(response.status_code, 200)
    def test_admin_can_view_any_ticket(self):

        admin = User.objects.create_user(
            username='ticket_admin',
            password='testpass123',
            role='admin'
        )

        self.client.login(
            username='ticket_admin',
            password='testpass123'
        )

        response = self.client.get(
            reverse(
                'tickets:ticket_detail',
                args=[self.ticket.id]
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_unauthenticated_user_is_redirected_to_login(self):

        response = self.client.get(
            reverse(
                'tickets:ticket_detail',
                args=[self.ticket.id]
            )
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)


    def test_nonexistent_ticket_returns_404(self):

        self.client.login(
            username='ticket_owner',
            password='testpass123'
        )

        response = self.client.get(
            reverse(
                'tickets:ticket_detail',
                args=[999999]
            )
        )

        self.assertEqual(response.status_code, 404)
