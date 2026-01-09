"""
Email service integration for AI Productivity Hub
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from typing import List, Optional, Dict, Any
import logging
from datetime import datetime
import asyncio
from jinja2 import Template
import os

from core.config import settings
from core.exceptions import EmailServiceError

logger = logging.getLogger(__name__)

class EmailService:
    """
    Email service for sending notifications, meeting invites, etc.
    """
    
    def __init__(self):
        self.smtp_server = None
        self.smtp_port = settings.SMTP_PORT
        self.smtp_username = settings.SMTP_USERNAME
        self.smtp_password = settings.SMTP_PASSWORD
        self.from_email = settings.SMTP_USERNAME
        
        # Email templates directory
        self.templates_dir = os.path.join(
            os.path.dirname(__file__),
            "..", "..", "templates", "email"
        )
        
        # Ensure templates directory exists
        os.makedirs(self.templates_dir, exist_ok=True)
    
    async def connect(self) -> bool:
        """
        Connect to SMTP server
        """
        try:
            if not all([self.smtp_server, self.smtp_username, self.smtp_password]):
                logger.warning("SMTP configuration incomplete")
                return False
            
            # Create SMTP connection
            self.smtp_connection = smtplib.SMTP(self.smtp_server, self.smtp_port)
            self.smtp_connection.starttls()
            self.smtp_connection.login(self.smtp_username, self.smtp_password)
            
            logger.info("Connected to SMTP server")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to SMTP server: {e}")
            return False
    
    async def disconnect(self):
        """
        Disconnect from SMTP server
        """
        if hasattr(self, 'smtp_connection'):
            try:
                self.smtp_connection.quit()
                logger.info("Disconnected from SMTP server")
            except Exception as e:
                logger.error(f"Error disconnecting from SMTP server: {e}")
    
    async def send_email(
        self,
        to: Union[str, List[str]],
        subject: str,
        body: str,
        html_body: Optional[str] = None,
        cc: Optional[Union[str, List[str]]] = None,
        bcc: Optional[Union[str, List[str]]] = None,
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> bool:
        """
        Send an email
        """
        try:
            # Ensure connection
            if not hasattr(self, 'smtp_connection'):
                if not await self.connect():
                    raise EmailServiceError("Failed to connect to SMTP server")
            
            # Prepare recipients
            if isinstance(to, str):
                to = [to]
            if cc and isinstance(cc, str):
                cc = [cc]
            if bcc and isinstance(bcc, str):
                bcc = [bcc]
            
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.from_email
            msg['To'] = ', '.join(to)
            
            if cc:
                msg['Cc'] = ', '.join(cc)
            
            # Add text body
            text_part = MIMEText(body, 'plain')
            msg.attach(text_part)
            
            # Add HTML body if provided
            if html_body:
                html_part = MIMEText(html_body, 'html')
                msg.attach(html_part)
            
            # Add attachments if any
            if attachments:
                for attachment in attachments:
                    if 'content' in attachment and 'filename' in attachment:
                        attachment_part = MIMEApplication(attachment['content'])
                        attachment_part.add_header(
                            'Content-Disposition',
                            'attachment',
                            filename=attachment['filename']
                        )
                        msg.attach(attachment_part)
            
            # Send email
            all_recipients = to.copy()
            if cc:
                all_recipients.extend(cc)
            if bcc:
                all_recipients.extend(bcc)
            
            self.smtp_connection.sendmail(
                self.from_email,
                all_recipients,
                msg.as_string()
            )
            
            logger.info(f"Email sent to {', '.join(to)} with subject: {subject}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            raise EmailServiceError(f"Failed to send email: {str(e)}")
    
    async def send_meeting_invite(
        self,
        to: Union[str, List[str]],
        meeting_data: Dict[str, Any],
        organizer: str,
        ical_content: Optional[str] = None
    ) -> bool:
        """
        Send meeting invitation
        """
        try:
            # Prepare meeting data
            meeting_title = meeting_data.get('title', 'Meeting Invitation')
            meeting_date = meeting_data.get('date_time')
            meeting_duration = meeting_data.get('duration', 60)
            meeting_location = meeting_data.get('location', 'Virtual Meeting')
            meeting_description = meeting_data.get('description', '')
            meeting_participants = meeting_data.get('participants', [])
            
            # Format date
            if isinstance(meeting_date, str):
                meeting_date = datetime.fromisoformat(meeting_date.replace('Z', '+00:00'))
            
            formatted_date = meeting_date.strftime('%A, %B %d, %Y') if meeting_date else 'TBD'
            formatted_time = meeting_date.strftime('%I:%M %p') if meeting_date else 'TBD'
            
            # Generate HTML email body
            html_body = self._render_template(
                'meeting_invite.html',
                {
                    'meeting_title': meeting_title,
                    'meeting_date': formatted_date,
                    'meeting_time': formatted_time,
                    'meeting_duration': meeting_duration,
                    'meeting_location': meeting_location,
                    'meeting_description': meeting_description,
                    'organizer': organizer,
                    'participants': meeting_participants
                }
            )
            
            # Generate plain text body
            text_body = f"""
Meeting Invitation: {meeting_title}

Date: {formatted_date}
Time: {formatted_time}
Duration: {meeting_duration} minutes
Location: {meeting_location}
Organizer: {organizer}

Description:
{meeting_description}

Participants:
{', '.join(meeting_participants)}

Please let us know if you can attend.
"""
            
            # Send email
            return await self.send_email(
                to=to,
                subject=f"Invitation: {meeting_title}",
                body=text_body,
                html_body=html_body
            )
            
        except Exception as e:
            logger.error(f"Failed to send meeting invite: {e}")
            raise EmailServiceError(f"Failed to send meeting invite: {str(e)}")
    
    async def send_task_assignment(
        self,
        to: Union[str, List[str]],
        task_data: Dict[str, Any],
        assigned_by: str
    ) -> bool:
        """
        Send task assignment notification
        """
        try:
            task_title = task_data.get('title', 'New Task')
            task_description = task_data.get('description', '')
            task_priority = task_data.get('priority', 'medium')
            task_due_date = task_data.get('due_date')
            task_status = task_data.get('status', 'pending')
            
            # Format due date
            if task_due_date and isinstance(task_due_date, str):
                task_due_date = datetime.fromisoformat(task_due_date.replace('Z', '+00:00'))
            
            formatted_due_date = task_due_date.strftime('%A, %B %d, %Y') if task_due_date else 'No deadline'
            
            # Generate HTML email body
            html_body = self._render_template(
                'task_assignment.html',
                {
                    'task_title': task_title,
                    'task_description': task_description,
                    'task_priority': task_priority.capitalize(),
                    'task_due_date': formatted_due_date,
                    'task_status': task_status.capitalize(),
                    'assigned_by': assigned_by
                }
            )
            
            # Generate plain text body
            text_body = f"""
New Task Assigned: {task_title}

Description:
{task_description}

Priority: {task_priority.capitalize()}
Due Date: {formatted_due_date}
Status: {task_status.capitalize()}
Assigned By: {assigned_by}

Please review and update the status as needed.
"""
            
            # Send email
            return await self.send_email(
                to=to,
                subject=f"Task Assigned: {task_title}",
                body=text_body,
                html_body=html_body
            )
            
        except Exception as e:
            logger.error(f"Failed to send task assignment: {e}")
            raise EmailServiceError(f"Failed to send task assignment: {str(e)}")
    
    async def send_reminder(
        self,
        to: Union[str, List[str]],
        reminder_type: str,
        reminder_data: Dict[str, Any]
    ) -> bool:
        """
        Send reminder notification
        """
        try:
            if reminder_type == 'meeting':
                return await self._send_meeting_reminder(to, reminder_data)
            elif reminder_type == 'task':
                return await self._send_task_reminder(to, reminder_data)
            else:
                logger.warning(f"Unknown reminder type: {reminder_type}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to send reminder: {e}")
            raise EmailServiceError(f"Failed to send reminder: {str(e)}")
    
    async def _send_meeting_reminder(
        self,
        to: Union[str, List[str]],
        meeting_data: Dict[str, Any]
    ) -> bool:
        """
        Send meeting reminder
        """
        meeting_title = meeting_data.get('title', 'Upcoming Meeting')
        meeting_date = meeting_data.get('date_time')
        meeting_location = meeting_data.get('location', 'Virtual Meeting')
        meeting_duration = meeting_data.get('duration', 60)
        
        # Format date
        if isinstance(meeting_date, str):
            meeting_date = datetime.fromisoformat(meeting_date.replace('Z', '+00:00'))
        
        formatted_date = meeting_date.strftime('%A, %B %d, %Y') if meeting_date else 'TBD'
        formatted_time = meeting_date.strftime('%I:%M %p') if meeting_date else 'TBD'
        
        # Calculate time until meeting
        if meeting_date:
            time_until = meeting_date - datetime.utcnow()
            hours_until = int(time_until.total_seconds() / 3600)
        else:
            hours_until = None
        
        # Generate HTML email body
        html_body = self._render_template(
            'meeting_reminder.html',
            {
                'meeting_title': meeting_title,
                'meeting_date': formatted_date,
                'meeting_time': formatted_time,
                'meeting_location': meeting_location,
                'meeting_duration': meeting_duration,
                'hours_until': hours_until
            }
        )
        
        # Generate plain text body
        text_body = f"""
Meeting Reminder: {meeting_title}

Date: {formatted_date}
Time: {formatted_time}
Location: {meeting_location}
Duration: {meeting_duration} minutes

This meeting is {'in ' + str(hours_until) + ' hours' if hours_until else 'scheduled soon'}.

Please be prepared.
"""
        
        # Send email
        return await self.send_email(
            to=to,
            subject=f"Reminder: {meeting_title}",
            body=text_body,
            html_body=html_body
        )
    
    async def _send_task_reminder(
        self,
        to: Union[str, List[str]],
        task_data: Dict[str, Any]
    ) -> bool:
        """
        Send task reminder
        """
        task_title = task_data.get('title', 'Task Reminder')
        task_description = task_data.get('description', '')
        task_due_date = task_data.get('due_date')
        task_priority = task_data.get('priority', 'medium')
        
        # Format due date
        if task_due_date and isinstance(task_due_date, str):
            task_due_date = datetime.fromisoformat(task_due_date.replace('Z', '+00:00'))
        
        formatted_due_date = task_due_date.strftime('%A, %B %d, %Y') if task_due_date else 'No deadline'
        
        # Calculate days until due
        if task_due_date:
            days_until = (task_due_date - datetime.utcnow()).days
        else:
            days_until = None
        
        # Generate HTML email body
        html_body = self._render_template(
            'task_reminder.html',
            {
                'task_title': task_title,
                'task_description': task_description,
                'task_due_date': formatted_due_date,
                'task_priority': task_priority.capitalize(),
                'days_until': days_until
            }
        )
        
        # Generate plain text body
        urgency = "URGENT" if task_priority == 'high' or (days_until is not None and days_until <= 1) else ""
        
        text_body = f"""
Task Reminder: {task_title} {urgency}

Description:
{task_description}

Due Date: {formatted_due_date}
Priority: {task_priority.capitalize()}
{'Due in ' + str(days_until) + ' days' if days_until is not None else ''}

Please complete this task as soon as possible.
"""
        
        # Send email
        return await self.send_email(
            to=to,
            subject=f"Task Reminder: {task_title}",
            body=text_body,
            html_body=html_body
        )
    
    async def send_summary_report(
        self,
        to: Union[str, List[str]],
        report_type: str,
        report_data: Dict[str, Any],
        period: str = "daily"
    ) -> bool:
        """
        Send summary report
        """
        try:
            if report_type == 'meetings':
                return await self._send_meetings_summary(to, report_data, period)
            elif report_type == 'tasks':
                return await self._send_tasks_summary(to, report_data, period)
            elif report_type == 'productivity':
                return await self._send_productivity_summary(to, report_data, period)
            else:
                logger.warning(f"Unknown report type: {report_type}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to send summary report: {e}")
            raise EmailServiceError(f"Failed to send summary report: {str(e)}")
    
    async def _send_meetings_summary(
        self,
        to: Union[str, List[str]],
        report_data: Dict[str, Any],
        period: str
    ) -> bool:
        """
        Send meetings summary
        """
        meetings = report_data.get('meetings', [])
        total_meetings = len(meetings)
        total_duration = sum(m.get('duration', 0) for m in meetings)
        
        # Generate HTML email body
        html_body = self._render_template(
            'meetings_summary.html',
            {
                'period': period.capitalize(),
                'total_meetings': total_meetings,
                'total_duration': total_duration,
                'meetings': meetings,
                'report_date': datetime.utcnow().strftime('%B %d, %Y')
            }
        )
        
        # Generate plain text body
        text_body = f"""
{period.capitalize()} Meetings Summary

Total Meetings: {total_meetings}
Total Duration: {total_duration} minutes

Upcoming Meetings:
"""
        
        for meeting in meetings[:10]:  # Show top 10 meetings
            text_body += f"- {meeting.get('title', 'Untitled')} at {meeting.get('time', 'TBD')}\n"
        
        if total_meetings > 10:
            text_body += f"... and {total_meetings - 10} more meetings\n"
        
        text_body += f"\nReport generated on {datetime.utcnow().strftime('%B %d, %Y')}"
        
        # Send email
        return await self.send_email(
            to=to,
            subject=f"{period.capitalize()} Meetings Summary",
            body=text_body,
            html_body=html_body
        )
    
    async def _send_tasks_summary(
        self,
        to: Union[str, List[str]],
        report_data: Dict[str, Any],
        period: str
    ) -> bool:
        """
        Send tasks summary
        """
        tasks = report_data.get('tasks', [])
        total_tasks = len(tasks)
        completed_tasks = sum(1 for t in tasks if t.get('status') == 'completed')
        pending_tasks = total_tasks - completed_tasks
        
        # Generate HTML email body
        html_body = self._render_template(
            'tasks_summary.html',
            {
                'period': period.capitalize(),
                'total_tasks': total_tasks,
                'completed_tasks': completed_tasks,
                'pending_tasks': pending_tasks,
                'completion_rate': (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0,
                'tasks': tasks,
                'report_date': datetime.utcnow().strftime('%B %d, %Y')
            }
        )
        
        # Generate plain text body
        text_body = f"""
{period.capitalize()} Tasks Summary

Total Tasks: {total_tasks}
Completed: {completed_tasks}
Pending: {pending_tasks}
Completion Rate: {((completed_tasks / total_tasks * 100) if total_tasks > 0 else 0):.1f}%

Pending Tasks:
"""
        
        for task in tasks[:10]:  # Show top 10 tasks
            if task.get('status') != 'completed':
                text_body += f"- {task.get('title', 'Untitled')} (Due: {task.get('due_date', 'No deadline')})\n"
        
        text_body += f"\nReport generated on {datetime.utcnow().strftime('%B %d, %Y')}"
        
        # Send email
        return await self.send_email(
            to=to,
            subject=f"{period.capitalize()} Tasks Summary",
            body=text_body,
            html_body=html_body
        )
    
    async def _send_productivity_summary(
        self,
        to: Union[str, List[str]],
        report_data: Dict[str, Any],
        period: str
    ) -> bool:
        """
        Send productivity summary
        """
        # Generate HTML email body
        html_body = self._render_template(
            'productivity_summary.html',
            {
                'period': period.capitalize(),
                'report_data': report_data,
                'report_date': datetime.utcnow().strftime('%B %d, %Y')
            }
        )
        
        # Generate plain text body
        text_body = f"""
{period.capitalize()} Productivity Summary

Meetings Attended: {report_data.get('meetings_attended', 0)}
Tasks Completed: {report_data.get('tasks_completed', 0)}
Time in Meetings: {report_data.get('meeting_time', 0)} minutes
Focus Time: {report_data.get('focus_time', 0)} minutes
Productivity Score: {report_data.get('productivity_score', 0)}/100

Key Insights:
{report_data.get('insights', 'No insights available')}

Report generated on {datetime.utcnow().strftime('%B %d, %Y')}
"""
        
        # Send email
        return await self.send_email(
            to=to,
            subject=f"{period.capitalize()} Productivity Summary",
            body=text_body,
            html_body=html_body
        )
    
    def _render_template(self, template_name: str, context: Dict[str, Any]) -> str:
        """
        Render email template
        """
        template_path = os.path.join(self.templates_dir, template_name)
        
        # Check if template exists
        if not os.path.exists(template_path):
            # Return simple HTML as fallback
            logger.warning(f"Template not found: {template_path}")
            return self._create_simple_html(context)
        
        try:
            with open(template_path, 'r') as f:
                template_content = f.read()
            
            template = Template(template_content)
            return template.render(**context)
            
        except Exception as e:
            logger.error(f"Failed to render template {template_name}: {e}")
            return self._create_simple_html(context)
    
    def _create_simple_html(self, context: Dict[str, Any]) -> str:
        """
        Create simple HTML email as fallback
        """
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>AI Productivity Hub</title>
            <style>
                body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
                .container { max-width: 600px; margin: 0 auto; padding: 20px; }
                .header { background-color: #1976d2; color: white; padding: 20px; text-align: center; }
                .content { padding: 20px; background-color: #f9f9f9; }
                .footer { padding: 20px; text-align: center; color: #666; font-size: 12px; }
                .button { background-color: #1976d2; color: white; padding: 10px 20px; text-decoration: none; border-radius: 4px; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>AI Productivity Hub</h1>
                </div>
                <div class="content">
                    <h2>Notification</h2>
                    <p>This is an automated notification from AI Productivity Hub.</p>
                    <p>Context: {{ context_summary }}</p>
                </div>
                <div class="footer">
                    <p>© 2024 AI Productivity Hub. All rights reserved.</p>
                    <p>This is an automated message, please do not reply.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        from jinja2 import Template
        template = Template(html)
        context_summary = str(context)[:200] + "..." if len(str(context)) > 200 else str(context)
        return template.render(context_summary=context_summary)
    
    async def send_welcome_email(self, to: str, user_name: str) -> bool:
        """
        Send welcome email to new user
        """
        try:
            html_body = self._render_template(
                'welcome.html',
                {
                    'user_name': user_name,
                    'welcome_date': datetime.utcnow().strftime('%B %d, %Y')
                }
            )
            
            text_body = f"""
Welcome to AI Productivity Hub, {user_name}!

We're excited to have you join our platform. Here's what you can do:

1. Schedule and manage meetings
2. Create and track tasks
3. Get AI-powered summaries
4. Receive smart reminders
5. Generate productivity reports

Get started by exploring the dashboard and trying out our AI assistant.

If you have any questions, feel free to reach out to our support team.

Best regards,
The AI Productivity Hub Team
"""
            
            return await self.send_email(
                to=to,
                subject="Welcome to AI Productivity Hub!",
                body=text_body,
                html_body=html_body
            )
            
        except Exception as e:
            logger.error(f"Failed to send welcome email: {e}")
            raise EmailServiceError(f"Failed to send welcome email: {str(e)}")
    
    async def send_password_reset(self, to: str, reset_link: str, user_name: str) -> bool:
        """
        Send password reset email
        """
        try:
            html_body = self._render_template(
                'password_reset.html',
                {
                    'user_name': user_name,
                    'reset_link': reset_link,
                    'expiry_hours': 24
                }
            )
            
            text_body = f"""
Password Reset Request

Hi {user_name},

We received a request to reset your password for AI Productivity Hub.

Click the link below to reset your password:
{reset_link}

This link will expire in 24 hours.

If you didn't request this password reset, please ignore this email.

Best regards,
AI Productivity Hub Team
"""
            
            return await self.send_email(
                to=to,
                subject="Reset Your AI Productivity Hub Password",
                body=text_body,
                html_body=html_body
            )
            
        except Exception as e:
            logger.error(f"Failed to send password reset email: {e}")
            raise EmailServiceError(f"Failed to send password reset email: {str(e)}")

# Create global instance
email_service = EmailService()