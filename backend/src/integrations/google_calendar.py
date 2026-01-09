"""
Google Calendar integration for AI Productivity Hub
"""
import os
import json
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Any, Union
import logging
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from core.config import settings
from core.exceptions import ExternalServiceError

logger = logging.getLogger(__name__)

# If modifying these scopes, delete the file token.json.
SCOPES = [
    'https://www.googleapis.com/auth/calendar',
    'https://www.googleapis.com/auth/calendar.events'
]

class GoogleCalendarClient:
    """
    Google Calendar integration client
    """
    
    def __init__(self):
        self.credentials = None
        self.service = None
        self.token_file = 'token.json'
        self.credentials_file = 'credentials.json'
        
        # Check if credentials are available
        if not settings.GOOGLE_CLIENT_ID or not settings.GOOGLE_CLIENT_SECRET:
            logger.warning("Google Calendar credentials not configured")
    
    def _prepare_event_data(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Prepare event data for Google Calendar API
        """
        event = {
            'summary': event_data.get('summary', event_data.get('title', 'Meeting')),
            'description': event_data.get('description', '')
        }
        
        if 'start_time' in event_data:
            start_time = event_data['start_time']
            duration = event_data.get('duration', 60)
            
            # Parse datetime
            if isinstance(start_time, str):
                start_time = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            
            # Set start and end times
            event['start'] = {
                'dateTime': start_time.isoformat(),
                'timeZone': 'UTC'
            }
            
            end_time = start_time + timedelta(minutes=duration)
            event['end'] = {
                'dateTime': end_time.isoformat(),
                'timeZone': 'UTC'
            }
        
        if 'location' in event_data:
            event['location'] = event_data['location']
        
        if 'participants' in event_data:
            attendees = []
            for participant in event_data['participants']:
                attendees.append({'email': participant})
            
            if attendees:
                event['attendees'] = attendees
        
        # Set default values if not provided
        if 'summary' not in event:
            event['summary'] = 'Meeting'
        
        if 'description' not in event:
            event['description'] = ''
        
        # Add conference data for virtual meetings
        if event_data.get('virtual_meeting', True):
            event['conferenceData'] = {
                'createRequest': {
                    'requestId': f'meeting-{uuid.uuid4().hex[:8]}',
                    'conferenceSolutionKey': {'type': 'hangoutsMeet'}
                }
            }
        
        return event
    
    def _format_event(self, event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Format Google Calendar event for internal use
        """
        try:
            # Extract basic info
            formatted = {
                'id': event.get('id'),
                'title': event.get('summary', 'Untitled Event'),
                'description': event.get('description', ''),
                'status': event.get('status', 'confirmed')
            }
            
            # Parse start and end times
            start = event.get('start', {})
            end = event.get('end', {})
            
            if 'dateTime' in start:
                formatted['start_time'] = start['dateTime']
            elif 'date' in start:
                formatted['start_time'] = start['date'] + 'T00:00:00Z'
            
            if 'dateTime' in end:
                formatted['end_time'] = end['dateTime']
            elif 'date' in end:
                formatted['end_time'] = end['date'] + 'T23:59:59Z'
            
            # Calculate duration
            if 'start_time' in formatted and 'end_time' in formatted:
                start_dt = datetime.fromisoformat(formatted['start_time'].replace('Z', '+00:00'))
                end_dt = datetime.fromisoformat(formatted['end_time'].replace('Z', '+00:00'))
                formatted['duration_minutes'] = int((end_dt - start_dt).total_seconds() / 60)
            
            # Extract location
            formatted['location'] = event.get('location', '')
            
            # Extract attendees
            attendees = event.get('attendees', [])
            formatted['participants'] = [attendee.get('email') for attendee in attendees if attendee.get('email')]
            
            # Extract organizer
            organizer = event.get('organizer', {})
            if organizer:
                formatted['organizer'] = organizer.get('email')
            
            # Extract conference link
            conference_data = event.get('conferenceData', {})
            if conference_data:
                entry_points = conference_data.get('entryPoints', [])
                for entry_point in entry_points:
                    if entry_point.get('entryPointType') == 'video':
                        formatted['meeting_link'] = entry_point.get('uri')
                        break
            
            # Extract hangout link
            if 'hangoutLink' in event:
                formatted['hangout_link'] = event['hangoutLink']
            
            # Extract creation and update times
            if 'created' in event:
                formatted['created_at'] = event['created']
            if 'updated' in event:
                formatted['updated_at'] = event['updated']
            
            return formatted
            
        except Exception as e:
            logger.error(f"Failed to format event: {e}")
            return None
    
    async def get_calendar_list(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Get list of user's calendars
        """
        try:
            if not self.service:
                if not await self.authenticate(user_id):
                    return []
            
            calendar_list = self.service.calendarList().list().execute()
            calendars = calendar_list.get('items', [])
            
            formatted_calendars = []
            for calendar in calendars:
                formatted_calendars.append({
                    'id': calendar.get('id'),
                    'summary': calendar.get('summary'),
                    'description': calendar.get('description', ''),
                    'primary': calendar.get('primary', False),
                    'time_zone': calendar.get('timeZone')
                })
            
            return formatted_calendars
            
        except Exception as e:
            logger.error(f"Failed to get calendar list: {e}")
            raise ExternalServiceError(f"Failed to get calendar list: {str(e)}")
    
    async def get_calendar_events(
        self,
        user_id: str,
        calendar_id: str = 'primary',
        time_min: Optional[str] = None,
        time_max: Optional[str] = None,
        max_results: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get events from specific calendar
        """
        try:
            if not self.service:
                if not await self.authenticate(user_id):
                    return []
            
            # Set default time range if not provided
            if not time_min:
                time_min = datetime.utcnow().isoformat() + 'Z'
            
            # Prepare request parameters
            params = {
                'calendarId': calendar_id,
                'timeMin': time_min,
                'maxResults': max_results,
                'singleEvents': True,
                'orderBy': 'startTime'
            }
            
            if time_max:
                params['timeMax'] = time_max
            
            # Execute request
            events_result = self.service.events().list(**params).execute()
            events = events_result.get('items', [])
            
            # Format events
            formatted_events = []
            for event in events:
                formatted = self._format_event(event)
                if formatted:
                    formatted_events.append(formatted)
            
            return formatted_events
            
        except Exception as e:
            logger.error(f"Failed to get calendar events: {e}")
            raise ExternalServiceError(f"Failed to get calendar events: {str(e)}")
    
    async def create_recurring_event(
        self,
        event_data: Dict[str, Any],
        user_id: str,
        recurrence_rule: str,
        calendar_id: str = 'primary'
    ) -> Optional[Dict[str, Any]]:
        """
        Create recurring calendar event
        """
        try:
            if not self.service:
                if not await self.authenticate(user_id):
                    return None
            
            # Prepare event data
            event = self._prepare_event_data(event_data)
            
            # Add recurrence rule
            event['recurrence'] = [recurrence_rule]
            
            # Create recurring event
            created_event = self.service.events().insert(
                calendarId=calendar_id,
                body=event
            ).execute()
            
            logger.info(f"Recurring calendar event created: {created_event.get('id')}")
            return created_event
            
        except Exception as e:
            logger.error(f"Failed to create recurring event: {e}")
            raise ExternalServiceError(f"Failed to create recurring event: {str(e)}")
    
    async def get_event_instances(
        self,
        event_id: str,
        user_id: str,
        calendar_id: str = 'primary',
        max_instances: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Get instances of a recurring event
        """
        try:
            if not self.service:
                if not await self.authenticate(user_id):
                    return []
            
            # Get event instances
            instances_result = self.service.events().instances(
                calendarId=calendar_id,
                eventId=event_id,
                maxResults=max_instances
            ).execute()
            
            instances = instances_result.get('items', [])
            
            # Format instances
            formatted_instances = []
            for instance in instances:
                formatted = self._format_event(instance)
                if formatted:
                    formatted_instances.append(formatted)
            
            return formatted_instances
            
        except Exception as e:
            logger.error(f"Failed to get event instances: {e}")
            raise ExternalServiceError(f"Failed to get event instances: {str(e)}")
    
    async def patch_event(
        self,
        event_id: str,
        updates: Dict[str, Any],
        user_id: str,
        calendar_id: str = 'primary'
    ) -> Optional[Dict[str, Any]]:
        """
        Patch (partial update) calendar event
        """
        try:
            if not self.service:
                if not await self.authenticate(user_id):
                    return None
            
            # Patch event
            patched_event = self.service.events().patch(
                calendarId=calendar_id,
                eventId=event_id,
                body=updates
            ).execute()
            
            logger.info(f"Calendar event patched: {event_id}")
            return patched_event
            
        except Exception as e:
            logger.error(f"Failed to patch event: {e}")
            raise ExternalServiceError(f"Failed to patch event: {str(e)}")
    
    async def quick_add_event(
        self,
        text: str,
        user_id: str,
        calendar_id: str = 'primary'
    ) -> Optional[Dict[str, Any]]:
        """
        Quick add event using natural language
        """
        try:
            if not self.service:
                if not await self.authenticate(user_id):
                    return None
            
            # Quick add event
            added_event = self.service.events().quickAdd(
                calendarId=calendar_id,
                text=text
            ).execute()
            
            logger.info(f"Quick add event created: {added_event.get('id')}")
            return added_event
            
        except Exception as e:
            logger.error(f"Failed to quick add event: {e}")
            raise ExternalServiceError(f"Failed to quick add event: {str(e)}")
    
    async def import_event(
        self,
        event_data: Dict[str, Any],
        user_id: str,
        calendar_id: str = 'primary'
    ) -> Optional[Dict[str, Any]]:
        """
        Import external event to calendar
        """
        try:
            if not self.service:
                if not await self.authenticate(user_id):
                    return None
            
            # Import event
            imported_event = self.service.events().import_(
                calendarId=calendar_id,
                body=event_data
            ).execute()
            
            logger.info(f"Event imported: {imported_event.get('id')}")
            return imported_event
            
        except Exception as e:
            logger.error(f"Failed to import event: {e}")
            raise ExternalServiceError(f"Failed to import event: {str(e)}")
    
    async def move_event(
        self,
        event_id: str,
        destination_calendar_id: str,
        user_id: str,
        source_calendar_id: str = 'primary'
    ) -> Optional[Dict[str, Any]]:
        """
        Move event between calendars
        """
        try:
            if not self.service:
                if not await self.authenticate(user_id):
                    return None
            
            # Move event
            moved_event = self.service.events().move(
                calendarId=source_calendar_id,
                eventId=event_id,
                destination=destination_calendar_id
            ).execute()
            
            logger.info(f"Event moved from {source_calendar_id} to {destination_calendar_id}: {event_id}")
            return moved_event
            
        except Exception as e:
            logger.error(f"Failed to move event: {e}")
            raise ExternalServiceError(f"Failed to move event: {str(e)}")
    
    async def watch_calendar(
        self,
        user_id: str,
        webhook_url: str,
        calendar_id: str = 'primary'
    ) -> Optional[Dict[str, Any]]:
        """
        Set up calendar watch for push notifications
        """
        try:
            if not self.service:
                if not await self.authenticate(user_id):
                    return None
            
            # Set up watch
            watch_request = {
                'id': f'watch-{uuid.uuid4().hex[:8]}',
                'type': 'web_hook',
                'address': webhook_url,
                'token': user_id
            }
            
            watch_response = self.service.events().watch(
                calendarId=calendar_id,
                body=watch_request
            ).execute()
            
            logger.info(f"Calendar watch set up: {watch_response.get('id')}")
            return watch_response
            
        except Exception as e:
            logger.error(f"Failed to set up calendar watch: {e}")
            raise ExternalServiceError(f"Failed to set up calendar watch: {str(e)}")
    
    async def stop_watch(
        self,
        channel_id: str,
        resource_id: str,
        user_id: str
    ) -> bool:
        """
        Stop calendar watch
        """
        try:
            if not self.service:
                if not await self.authenticate(user_id):
                    return False
            
            # Stop watch
            stop_request = {
                'id': channel_id,
                'resourceId': resource_id
            }
            
            self.service.channels().stop(body=stop_request).execute()
            
            logger.info(f"Calendar watch stopped: {channel_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to stop calendar watch: {e}")
            raise ExternalServiceError(f"Failed to stop calendar watch: {str(e)}")

# Create global instance
google_calendar_client = GoogleCalendarClient()