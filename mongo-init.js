// Create initial collections and indexes
db = db.getSiblingDB('ai_productivity_hub');

// Create collections
db.createCollection('users');
db.createCollection('meetings');
db.createCollection('tasks');
db.createCollection('chat_sessions');
db.createCollection('chat_messages');
db.createCollection('notifications');
db.createCollection('agent_execution_logs');
db.createCollection('user_analytics');
db.createCollection('file_storage');

// Create indexes for users
db.users.createIndex({ email: 1 }, { unique: true });
db.users.createIndex({ google_id: 1 }, { sparse: true });
db.users.createIndex({ created_at: -1 });

// Create indexes for meetings
db.meetings.createIndex({ organizer_id: 1, date_time: 1 });
db.meetings.createIndex({ date_time: 1 });
db.meetings.createIndex({ status: 1 });
db.meetings.createIndex({ participants: 1 });

// Create indexes for tasks
db.tasks.createIndex({ assigned_to: 1, due_date: 1 });
db.tasks.createIndex({ meeting_id: 1 });
db.tasks.createIndex({ due_date: 1 });
db.tasks.createIndex({ priority: 1 });
db.tasks.createIndex({ status: 1 });

// Create indexes for chat
db.chat_sessions.createIndex({ user_id: 1, is_active: 1 });
db.chat_messages.createIndex({ session_id: 1, created_at: 1 });

// Create indexes for notifications
db.notifications.createIndex({ user_id: 1, is_read: 1, created_at: -1 });
db.notifications.createIndex({ expires_at: 1 }, { expireAfterSeconds: 0 });

// Create TTL index for notifications (auto-delete after 30 days)
db.notifications.createIndex({ created_at: 1 }, { expireAfterSeconds: 2592000 });

print('MongoDB initialization completed!');