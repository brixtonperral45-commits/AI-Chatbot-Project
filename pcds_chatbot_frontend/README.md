# PCDS School Chatbot - Frontend

A modern, responsive web application for PCDS School's AI-powered chatbot system. Built with HTML5, CSS3, and JavaScript ES6+.

## 🚀 Features

### Core Functionality
- **AI-Powered Chat**: Intelligent conversations with context-aware responses
- **Multi-language Support**: Communicate in multiple languages
- **Voice Input**: Speak your questions using voice recognition
- **File Upload**: Share documents, images, and files for context
- **Real-time Chat**: Instant responses with typing indicators

### User Management
- **User Authentication**: Secure login and registration system
- **Profile Management**: Complete user profile with avatar upload
- **Password Management**: Secure password change with strength validation
- **Two-Factor Authentication**: Enhanced security with 2FA support
- **Session Management**: View and manage active sessions

### User Experience
- **Responsive Design**: Works perfectly on all devices
- **Dark/Light Theme**: Customizable appearance
- **Accessibility**: WCAG compliant with keyboard navigation
- **Progressive Web App**: Installable PWA with offline support
- **Toast Notifications**: User-friendly feedback system

### Data Management
- **Chat History**: Save and search through conversation history
- **Data Export**: Download your data in JSON format
- **Privacy Controls**: Granular privacy settings
- **Account Deletion**: Complete account removal with confirmation

## 🛠️ Technology Stack

### Frontend Framework
- **HTML5**: Semantic markup with accessibility features
- **CSS3**: Custom properties, Flexbox, Grid, and animations
- **JavaScript ES6+**: Classes, modules, async/await, and modern APIs

### UI/UX Libraries
- **Bootstrap 5**: Responsive grid system and components
- **Font Awesome 6**: Comprehensive icon library
- **Animate.css**: Smooth animations and transitions
- **Google Fonts**: Inter font family for modern typography

### Development Tools
- **Local Storage**: Client-side data persistence
- **Service Workers**: PWA functionality and caching
- **Web APIs**: Speech recognition, file handling, notifications

## 📁 Project Structure

```
pcds_chatbot_frontend/
├── index.html              # Landing page
├── pages/                  # Application pages
│   ├── chat.html          # Main chat interface
│   ├── history.html       # Chat history page
│   ├── profile.html       # User profile management
│   ├── settings.html      # Application settings
│   ├── login.html         # User login
│   ├── register.html      # User registration
│   ├── forgot-password.html # Password recovery
│   ├── reset-password.html  # Password reset
│   ├── help.html          # Help and documentation
│   └── about.html         # About the application
├── css/                   # Stylesheets
│   ├── style.css          # Main stylesheet
│   ├── responsive.css     # Responsive design
│   ├── chat.css           # Chat-specific styles
│   ├── auth.css           # Authentication styles
│   └── themes.css         # Theme definitions
├── js/                    # JavaScript modules
│   ├── utils.js           # Utility functions
│   ├── auth.js            # Authentication module
│   ├── app.js             # Main chat application
│   ├── history.js         # History management
│   └── profile.js         # Profile management
├── data/                  # Static data files
│   └── mock-data.json     # Sample data for testing
├── assets/                # Static assets
│   ├── images/           # Image files
│   ├── icons/            # Icon files
│   └── fonts/            # Custom fonts
└── README.md             # This file
```

## 🚀 Getting Started

### Prerequisites
- Modern web browser (Chrome 90+, Firefox 88+, Safari 14+)
- Local web server (for development)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd pcds_chatbot_frontend
   ```

2. **Start a local server**
   ```bash
   # Using Python (recommended)
   python -m http.server 8000

   # Or using Node.js
   npx http-server -p 8000

   # Or using PHP
   php -S localhost:8000
   ```

3. **Open in browser**
   ```
   http://localhost:8000
   ```

### Development Setup

1. **File Structure**: All files are organized in a logical structure
2. **Modular Code**: JavaScript is split into focused modules
3. **CSS Architecture**: Organized stylesheets with clear naming
4. **Responsive Design**: Mobile-first approach with breakpoints

## 📱 Pages Overview

### Public Pages
- **index.html**: Landing page with feature overview
- **login.html**: User authentication
- **register.html**: New user registration
- **forgot-password.html**: Password recovery
- **reset-password.html**: Password reset flow

### Protected Pages
- **chat.html**: Main chat interface with AI
- **history.html**: Conversation history and search
- **profile.html**: User profile management
- **settings.html**: Application preferences
- **help.html**: Help center and FAQ
- **about.html**: Application information

## 🎨 Styling Guide

### CSS Architecture
- **style.css**: Main stylesheet with custom properties
- **responsive.css**: Media queries and responsive utilities
- **chat.css**: Chat-specific styling
- **auth.css**: Authentication page styles

### Design System
- **Colors**: Primary (#007bff), Success (#28a745), Danger (#dc3545)
- **Typography**: Inter font family with responsive sizing
- **Spacing**: Consistent 8px grid system
- **Components**: Reusable Bootstrap components with custom styling

### Themes
- **Light Theme**: Default clean appearance
- **Dark Theme**: Easy on the eyes for extended use
- **Auto Theme**: Follows system preference

## 🔧 JavaScript Modules

### Core Modules
- **utils.js**: Common utility functions and helpers
- **auth.js**: Authentication state management
- **app.js**: Main chat application logic

### Feature Modules
- **history.js**: Chat history management
- **profile.js**: User profile operations

### Key Features
- **Modular Architecture**: Each module has a single responsibility
- **Error Handling**: Comprehensive error management
- **Performance**: Optimized for speed and memory usage
- **Accessibility**: Keyboard navigation and screen reader support

## 📊 Data Management

### Local Storage Keys
- `auth_token`: User authentication token
- `user`: User profile information
- `user_preferences`: Application settings
- `chat_sessions`: Chat conversation history
- `theme`: Current theme preference

### Data Export
- JSON format for data portability
- Includes profile, preferences, and chat history
- GDPR compliant data export functionality

## 🔒 Security Features

### Authentication
- Secure password hashing (client-side)
- Session management with timeouts
- Two-factor authentication support
- Secure logout with data cleanup

### Data Protection
- Local storage encryption
- Secure file upload validation
- Privacy controls for data collection
- Account deletion with complete data removal

## 📱 Progressive Web App

### PWA Features
- **Installable**: Add to home screen on mobile devices
- **Offline Support**: Basic functionality without internet
- **Push Notifications**: Chat notifications (future feature)
- **Background Sync**: Message synchronization

### Service Worker
- Caches static assets for offline use
- Handles background tasks
- Manages push notification subscriptions

## 🧪 Testing

### Manual Testing
1. **Cross-browser Testing**: Chrome, Firefox, Safari, Edge
2. **Mobile Testing**: iOS Safari, Chrome Mobile
3. **Accessibility Testing**: Keyboard navigation, screen readers

### Performance Testing
- **Lighthouse Audit**: Performance, accessibility, SEO
- **Page Load Speed**: Optimize for < 3 second load times
- **Memory Usage**: Monitor for memory leaks

## 🚀 Deployment

### Production Build
1. **Minification**: Minify CSS and JavaScript
2. **Image Optimization**: Compress images and icons
3. **Caching**: Set appropriate cache headers
4. **CDN**: Use CDN for static assets

### Hosting Options
- **Static Hosting**: Netlify, Vercel, GitHub Pages
- **Traditional Hosting**: Apache, Nginx with PHP
- **Cloud Hosting**: AWS S3, Google Cloud Storage

## 🤝 Contributing

### Development Guidelines
1. **Code Style**: Consistent JavaScript and CSS formatting
2. **Documentation**: Comment complex logic
3. **Testing**: Test on multiple devices and browsers
4. **Performance**: Optimize for speed and accessibility

### Pull Request Process
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

### Getting Help
- **Documentation**: Check the help section in the app
- **Issues**: Report bugs on GitHub
- **Email**: support@pcds.edu.ph
- **Phone**: +63-2-123-4567

### Community
- **Forum**: Join our community discussions
- **Newsletter**: Stay updated with latest features
- **Social Media**: Follow us for updates

## 🔄 Changelog

### Version 1.0.0
- Initial release with core chat functionality
- User authentication and profile management
- Responsive design for all devices
- PWA support with offline capabilities
- Multi-language support
- Voice input and file upload features

---

**Built with ❤️ for PCDS School Community**