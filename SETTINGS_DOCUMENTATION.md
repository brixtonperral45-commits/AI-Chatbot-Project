# Settings System Documentation

## Overview

The PCDS Chatbot now has a complete, fully functional settings system that includes:

- **Account Settings** - Manage user details (name, email)
- **Preferences** - Theme, language, and privacy preferences
- **Notification Settings** - Email, push notifications, and quiet hours
- **Privacy & Security** - Profile visibility, activity status, messaging controls
- **Password Management** - Secure password change with strength indicator

## Architecture

### Models

#### 1. UserProfile (Extended)
Extended with new fields for user preferences and privacy settings:
- `theme` - Light/Dark/Auto mode
- `language` - Preferred language (English/Filipino/Spanish)
- `profile_visibility` - Public/Friends Only/Private
- `show_activity_status` - Boolean flag for activity visibility
- `allow_messages` - Boolean flag to allow direct messages

#### 2. NotificationSettings (New)
Manages all notification preferences for users:
- **Email Notifications**: Chat messages, FAQ updates, system alerts, weekly summary
- **Push Notifications**: Messages, reminders, updates
- **Frequency Control**: Instant/Hourly/Daily/Weekly digests
- **Quiet Hours**: Time-based notification suppression

#### 3. ApplicationSettings (New)
Global application settings for administrators:
- **Site Status**: Maintenance/Active/Limited Access
- **Chatbot Configuration**: Model, context length, temperature
- **Rate Limiting**: Enable/disable and messages per hour
- **Security**: Email verification, 2FA, session timeout

### Forms

- **UserDetailsForm** - Update name and email
- **PreferencesForm** - Theme, language, privacy preferences
- **NotificationSettingsForm** - All notification configurations
- **PasswordChangeFormCustom** - Secure password change

### Views

All settings views are protected with `@login_required` and `@csrf_protect` decorators:

1. **settings_view** (`/accounts/settings/`)
   - Main settings dashboard
   - Overview of all settings sections

2. **account_settings_view** (`/accounts/settings/account/`)
   - Update first name, last name, email
   - Shows account information

3. **preferences_view** (`/accounts/settings/preferences/`)
   - Theme selection (Light/Dark/Auto)
   - Language preference
   - Privacy settings

4. **notifications_view** (`/accounts/settings/notifications/`)
   - Email notification options
   - Push notification options
   - Notification frequency
   - Quiet hours setup

5. **privacy_settings_view** (`/accounts/settings/privacy/`)
   - Profile visibility control
   - Activity status visibility
   - Message permissions
   - 2FA setup (placeholder)

6. **change_password_view** (`/accounts/settings/change-password/`)
   - Secure password change
   - Password strength indicator
   - Security activity log

## URLs

Settings are accessible under `/accounts/settings/`:

```
/accounts/settings/                 # Main settings dashboard
/accounts/settings/account/         # Account settings
/accounts/settings/preferences/     # Preferences
/accounts/settings/notifications/   # Notification settings
/accounts/settings/privacy/         # Privacy & security
/accounts/settings/change-password/ # Password change
```

## Templates

Professional Bootstrap 5 templates with responsive design:

- `settings.html` - Dashboard with cards for each section
- `account_settings.html` - Account information form
- `preferences.html` - Theme/language/privacy selector
- `notifications.html` - Comprehensive notification controls with live summary
- `privacy_settings.html` - Privacy and security controls
- `change_password.html` - Password change with strength meter

All templates feature:
- Responsive sidebar navigation
- Form validation feedback
- Helpful hints and descriptions
- Interactive elements (toggles, switches, summaries)
- Consistent Bootstrap styling

## Features

### 1. Account Settings
- Update first name, last name, email
- View account creation date and last login
- View account information summary

### 2. Preferences
- **Theme Selection**:
  - Light mode (☀️)
  - Dark mode (🌙)
  - Auto/System (automatic based on OS)
- **Language Selection**:
  - English (en)
  - Filipino (fil)
  - Spanish (es)
- **Privacy Settings**:
  - Profile Visibility (Public/Friends/Private)
  - Activity Status visibility
  - Direct messaging permissions

### 3. Notifications
- **Email Notifications**:
  - New chat messages
  - FAQ updates
  - System alerts
  - Weekly activity summary
- **Push Notifications**:
  - In-app messages
  - Reminders
  - Content updates
- **Frequency Control**:
  - Instant notifications
  - Hourly digest
  - Daily digest
  - Weekly digest
- **Quiet Hours**:
  - Enable/disable quiet hours
  - Set start and end times
  - Suppress all notifications during these hours

### 4. Privacy & Security
- **Profile Visibility**:
  - Public (visible to everyone)
  - Friends Only (visible to friends)
  - Private (only visible to user)
- **Activity Status**:
  - Show/hide when online
- **Direct Messaging**:
  - Allow/block direct messages from other users
- **Security Features**:
  - 2FA setup (placeholder)
  - Recent login history
  - Account creation date

### 5. Password Management
- **Secure Change**:
  - Requires current password verification
  - New password confirmation
- **Password Strength Indicator**:
  - Real-time strength meter (Weak/Fair/Good/Strong)
  - Requirements checker:
    - At least 8 characters
    - Uppercase letter
    - Lowercase letter
    - Number
- **Security Tips**:
  - Guidelines for strong passwords
  - Recent security activity log

## Admin Interface

Full Django admin integration with:

### UserProfile Admin
- Displays user type, student ID, grade level, theme, language
- Filters by user type, grade level, section, theme, language, profile visibility
- Search by username, name, student ID, phone number
- Organized fieldsets for different sections

### NotificationSettings Admin
- Displays notification status and frequency
- Filters by notification frequency, quiet hours, notification types
- Search by username and email
- Grouped fieldsets for email, push, frequency, and quiet hours

### ApplicationSettings Admin
- Single instance protection (only one settings object)
- Organizes settings by category
- Prevents accidental deletion
- Allows only site admins to edit

## Signal Handlers

Automatic profile and notification settings creation:
```python
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)
        NotificationSettings.objects.create(user=instance)
```

When a new user is created, both UserProfile and NotificationSettings are automatically created.

## Management Commands

### init_settings
Initializes the ApplicationSettings singleton:
```bash
python manage.py init_settings
```

This creates default application settings if they don't exist.

## Usage Examples

### Access Settings Dashboard
```
Navigate to: /accounts/settings/
```

### Update Theme Preference
```
POST to /accounts/settings/preferences/
With data: {'theme': 'dark', 'language': 'en', ...}
```

### Configure Notifications
```
POST to /accounts/settings/notifications/
With data: {
    'email_chat_messages': True,
    'push_messages': True,
    'notification_frequency': 'daily',
    'enable_quiet_hours': True,
    'quiet_hours_start': '22:00',
    'quiet_hours_end': '08:00'
}
```

### Change Password
```
POST to /accounts/settings/change-password/
With data: {
    'old_password': 'current_password',
    'new_password1': 'new_secure_password',
    'new_password2': 'new_secure_password'
}
```

## Security Considerations

1. **CSRF Protection**: All forms include CSRF tokens
2. **Login Required**: All settings views require authentication
3. **Password Security**:
   - Verified using Django's `PasswordChangeForm`
   - Real-time strength validation
   - Session persisted after change
4. **Access Control**: Users can only modify their own settings
5. **Data Privacy**: Settings isolated per user account

## Database

### New Tables
- `accounts_notificationsettings` - Notification preferences
- `accounts_applicationsettings` - Global application settings

### Modified Tables
- `accounts_userprofile` - Added new preference columns

## Testing the System

1. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

2. **Initialize application settings**:
   ```bash
   python manage.py init_settings
   ```

3. **Create a test user** (if needed):
   ```bash
   python manage.py createsuperuser
   ```

4. **Access the settings**:
   - Settings Dashboard: `http://localhost:8000/accounts/settings/`
   - Account Settings: `http://localhost:8000/accounts/settings/account/`
   - Preferences: `http://localhost:8000/accounts/settings/preferences/`
   - Notifications: `http://localhost:8000/accounts/settings/notifications/`
   - Privacy: `http://localhost:8000/accounts/settings/privacy/`
   - Change Password: `http://localhost:8000/accounts/settings/change-password/`

## Future Enhancements

Potential features for future releases:

1. **Advanced Privacy Controls**
   - Custom friend lists
   - Block/unblock users
   - Content privacy levels

2. **Enhanced Notifications**
   - SMS notifications
   - Calendar integration
   - Notification history

3. **Data Management**
   - Export user data (GDPR compliance)
   - Import settings
   - Delete account feature

4. **Two-Factor Authentication**
   - Email verification
   - TOTP app support
   - SMS verification

5. **Account Recovery**
   - Recovery codes
   - Recovery email
   - Security questions

6. **Session Management**
   - Active sessions list
   - Remote logout
   - Device management

## Support

For issues or questions about the settings system, please contact the development team or check the documentation in the admin interface.
