// API Endpoints
export const API_ENDPOINTS = {
  // Auth endpoints
  LOGIN: '/api/v1/auth/login',
  REGISTER: '/api/v1/auth/register',
  LOGOUT: '/api/v1/auth/logout',
  REFRESH_TOKEN: '/api/v1/auth/refresh',
  GOOGLE_AUTH: '/api/v1/auth/google',
  PROFILE: '/api/v1/auth/profile',
  CHANGE_PASSWORD: '/api/v1/auth/change-password',
  FORGOT_PASSWORD: '/api/v1/auth/forgot-password',
  RESET_PASSWORD: '/api/v1/auth/reset-password',
  VERIFY_EMAIL: '/api/v1/auth/verify-email',

  // Chat endpoints
  CHAT_SEND: '/api/v1/chat/send',
  CHAT_SESSIONS: '/api/v1/chat/sessions',
  CHAT_HISTORY: '/api/v1/chat/sessions/:sessionId/messages',

  // Meeting endpoints
  MEETINGS: '/api/v1/meetings',
  MEETING_DETAIL: '/api/v1/meetings/:meetingId',
  MEETING_SUMMARIZE: '/api/v1/meetings/:meetingId/summarize',
  MEETING_TRANSCRIPT: '/api/v1/meetings/:meetingId/transcript',
  MEETING_ACTION_ITEMS: '/api/v1/meetings/:meetingId/action-items',

  // Task endpoints
  TASKS: '/api/v1/tasks',
  TASK_DETAIL: '/api/v1/tasks/:taskId',
  TASK_COMPLETE: '/api/v1/tasks/:taskId/complete',

  // LLM endpoints
  LLM_PROVIDERS: '/api/v1/llm-providers',
  LLM_SET_PROVIDER: '/api/v1/llm-providers/set',

  // Agent endpoints
  AGENTS: '/api/v1/agents',
  AGENT_STATUS: '/api/v1/agents/:agentId/status',
  AGENT_EXECUTE: '/api/v1/agents/:agentId/execute',

  // Dashboard endpoints
  DASHBOARD_STATS: '/api/v1/dashboard/stats',
  DASHBOARD_UPCOMING: '/api/v1/dashboard/upcoming',
  DASHBOARD_RECENT: '/api/v1/dashboard/recent',
};

// WebSocket message types
export const WS_MESSAGE_TYPES = {
  // Client to server
  CHAT_MESSAGE: 'chat_message',
  TYPING: 'typing',
  PING: 'ping',
  SUBSCRIBE: 'subscribe',
  UNSUBSCRIBE: 'unsubscribe',
  GET_HISTORY: 'get_history',

  // Server to client
  CHAT_RESPONSE: 'chat_response',
  AGENT_UPDATE: 'agent_update',
  TASK_UPDATE: 'task_update',
  MEETING_UPDATE: 'meeting_update',
  NOTIFICATION: 'notification',
  ERROR: 'error',
  PONG: 'pong',
};

// Agent types
export const AGENT_TYPES = {
  ORCHESTRATOR: 'orchestrator',
  MEETING_SUMMARIZER: 'meeting_summarizer',
  SCHEDULING: 'scheduling',
  REMINDER: 'reminder',
  DATA_RETRIEVAL: 'data_retrieval',
  NOTIFICATION: 'notification',
  ANALYTICS: 'analytics',
};

// LLM Providers
export const LLM_PROVIDERS = {
  OPENAI: {
    id: 'openai',
    name: 'OpenAI GPT',
    description: 'Best for complex reasoning and creative tasks',
    icon: '🤖',
    models: ['gpt-4', 'gpt-4-turbo', 'gpt-3.5-turbo'],
    defaultModel: 'gpt-4',
  },
  GEMINI: {
    id: 'gemini',
    name: 'Google Gemini',
    description: 'Fast and efficient for productivity tasks',
    icon: '🔮',
    models: ['gemini-pro', 'gemini-pro-vision'],
    defaultModel: 'gemini-pro',
  },
};

// Task priorities
export const TASK_PRIORITIES = {
  LOW: {
    value: 'low',
    label: 'Low',
    color: 'info',
    icon: '⬇️',
  },
  MEDIUM: {
    value: 'medium',
    label: 'Medium',
    color: 'warning',
    icon: '➡️',
  },
  HIGH: {
    value: 'high',
    label: 'High',
    color: 'error',
    icon: '⬆️',
  },
  CRITICAL: {
    value: 'critical',
    label: 'Critical',
    color: 'error',
    icon: '🚨',
  },
};

// Task statuses
export const TASK_STATUSES = {
  PENDING: {
    value: 'pending',
    label: 'Pending',
    color: 'default',
    icon: '⏳',
  },
  IN_PROGRESS: {
    value: 'in_progress',
    label: 'In Progress',
    color: 'primary',
    icon: '🚀',
  },
  COMPLETED: {
    value: 'completed',
    label: 'Completed',
    color: 'success',
    icon: '✅',
  },
  CANCELLED: {
    value: 'cancelled',
    label: 'Cancelled',
    color: 'error',
    icon: '❌',
  },
  BLOCKED: {
    value: 'blocked',
    label: 'Blocked',
    color: 'warning',
    icon: '🚧',
  },
};

// Meeting statuses
export const MEETING_STATUSES = {
  SCHEDULED: {
    value: 'scheduled',
    label: 'Scheduled',
    color: 'primary',
  },
  IN_PROGRESS: {
    value: 'in_progress',
    label: 'In Progress',
    color: 'warning',
  },
  COMPLETED: {
    value: 'completed',
    label: 'Completed',
    color: 'success',
  },
  CANCELLED: {
    value: 'cancelled',
    label: 'Cancelled',
    color: 'error',
  },
  RESCHEDULED: {
    value: 'rescheduled',
    label: 'Rescheduled',
    color: 'info',
  },
};

// Notification types
export const NOTIFICATION_TYPES = {
  INFO: 'info',
  SUCCESS: 'success',
  WARNING: 'warning',
  ERROR: 'error',
  MEETING: 'meeting',
  TASK: 'task',
  REMINDER: 'reminder',
};

// Date formats
export const DATE_FORMATS = {
  DISPLAY_DATE: 'MMM dd, yyyy',
  DISPLAY_TIME: 'hh:mm a',
  DISPLAY_DATETIME: 'MMM dd, yyyy hh:mm a',
  ISO_DATE: 'yyyy-MM-dd',
  ISO_DATETIME: "yyyy-MM-dd'T'HH:mm:ss",
  API_DATE: 'YYYY-MM-DD',
  API_DATETIME: 'YYYY-MM-DDTHH:mm:ss',
};

// Time intervals in milliseconds
export const TIME_INTERVALS = {
  SECOND: 1000,
  MINUTE: 60 * 1000,
  HOUR: 60 * 60 * 1000,
  DAY: 24 * 60 * 60 * 1000,
  WEEK: 7 * 24 * 60 * 60 * 1000,
};

// WebSocket connection status
export const WS_CONNECTION_STATUS = {
  CONNECTING: 'connecting',
  CONNECTED: 'connected',
  DISCONNECTED: 'disconnected',
  RECONNECTING: 'reconnecting',
  ERROR: 'error',
};

// Cache keys
export const CACHE_KEYS = {
  USER_PROFILE: 'user_profile',
  CHAT_SESSIONS: 'chat_sessions',
  MEETINGS: 'meetings',
  TASKS: 'tasks',
  LLM_PROVIDERS: 'llm_providers',
  DASHBOARD_STATS: 'dashboard_stats',
};

// Local storage keys
export const STORAGE_KEYS = {
  TOKEN: 'token',
  USER: 'user',
  CHAT_HISTORY: 'chat_history',
  SELECTED_LLM: 'selected_llm',
  THEME_MODE: 'theme_mode',
  SIDEBAR_COLLAPSED: 'sidebar_collapsed',
};

// Pagination defaults
export const PAGINATION_DEFAULTS = {
  PAGE_SIZE: 10,
  PAGE_SIZE_OPTIONS: [10, 25, 50, 100],
  DEFAULT_PAGE: 1,
};

// Validation patterns
export const VALIDATION_PATTERNS = {
  EMAIL: /^[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}$/i,
  PASSWORD: /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$/,
  PHONE: /^[\+]?[1-9][\d]{0,15}$/,
  URL: /^(https?:\/\/)?([\da-z\.-]+)\.([a-z\.]{2,6})([\/\w \.-]*)*\/?$/,
};

// Error messages
export const ERROR_MESSAGES = {
  // General errors
  NETWORK_ERROR: 'Network error. Please check your connection.',
  SERVER_ERROR: 'Server error. Please try again later.',
  UNAUTHORIZED: 'You need to login to access this resource.',
  FORBIDDEN: 'You do not have permission to access this resource.',
  NOT_FOUND: 'The requested resource was not found.',
  VALIDATION_ERROR: 'Please check your input and try again.',
  TIMEOUT_ERROR: 'Request timed out. Please try again.',

  // Auth errors
  INVALID_CREDENTIALS: 'Invalid email or password.',
  EMAIL_EXISTS: 'Email already exists.',
  INVALID_TOKEN: 'Invalid or expired token.',
  PASSWORD_MISMATCH: 'Passwords do not match.',
  WEAK_PASSWORD: 'Password must be at least 8 characters long and contain uppercase, lowercase, number, and special character.',

  // Chat errors
  EMPTY_MESSAGE: 'Message cannot be empty.',
  MESSAGE_TOO_LONG: 'Message is too long (max 5000 characters).',
  SESSION_EXPIRED: 'Chat session has expired.',

  // File errors
  FILE_TOO_LARGE: 'File size exceeds the limit (10MB).',
  INVALID_FILE_TYPE: 'Invalid file type. Please upload supported formats.',
  UPLOAD_FAILED: 'File upload failed. Please try again.',
};

// Success messages
export const SUCCESS_MESSAGES = {
  LOGIN_SUCCESS: 'Logged in successfully!',
  LOGOUT_SUCCESS: 'Logged out successfully!',
  REGISTER_SUCCESS: 'Registration successful! Please check your email to verify your account.',
  PROFILE_UPDATE_SUCCESS: 'Profile updated successfully!',
  PASSWORD_CHANGE_SUCCESS: 'Password changed successfully!',
  MEETING_CREATED: 'Meeting created successfully!',
  MEETING_UPDATED: 'Meeting updated successfully!',
  MEETING_DELETED: 'Meeting deleted successfully!',
  TASK_CREATED: 'Task created successfully!',
  TASK_UPDATED: 'Task updated successfully!',
  TASK_DELETED: 'Task deleted successfully!',
  FILE_UPLOAD_SUCCESS: 'File uploaded successfully!',
};

// Default values
export const DEFAULTS = {
  // Meeting defaults
  MEETING_DURATION: 60, // minutes
  MEETING_BUFFER: 15, // minutes
  MEETING_REMINDER: 30, // minutes

  // Task defaults
  TASK_DUE_DAYS: 7, // days from now
  TASK_REMINDER_HOURS: 24, // hours before due

  // Chat defaults
  CHAT_HISTORY_LIMIT: 50,
  TYPING_TIMEOUT: 1000, // ms
  MESSAGE_MAX_LENGTH: 5000,

  // UI defaults
  AUTO_HIDE_DURATION: 3000, // ms for snackbars
  DEBOUNCE_DELAY: 300, // ms for search inputs
  ANIMATION_DURATION: 300, // ms for transitions

  // Pagination defaults
  DEFAULT_PAGE_SIZE: 20,
  INFINITE_SCROLL_THRESHOLD: 100, // pixels from bottom
};

// Feature flags
export const FEATURE_FLAGS = {
  ENABLE_VOICE_INPUT: true,
  ENABLE_FILE_UPLOAD: true,
  ENABLE_GOOGLE_CALENDAR: true,
  ENABLE_EMAIL_NOTIFICATIONS: true,
  ENABLE_ANALYTICS: true,
  ENABLE_THEME_SWITCHER: true,
};

export default {
  API_ENDPOINTS,
  WS_MESSAGE_TYPES,
  AGENT_TYPES,
  LLM_PROVIDERS,
  TASK_PRIORITIES,
  TASK_STATUSES,
  MEETING_STATUSES,
  NOTIFICATION_TYPES,
  DATE_FORMATS,
  TIME_INTERVALS,
  WS_CONNECTION_STATUS,
  CACHE_KEYS,
  STORAGE_KEYS,
  PAGINATION_DEFAULTS,
  VALIDATION_PATTERNS,
  ERROR_MESSAGES,
  SUCCESS_MESSAGES,
  DEFAULTS,
  FEATURE_FLAGS,
};