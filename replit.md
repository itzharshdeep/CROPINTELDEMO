# CropIntel

## Overview

CropIntel is a comprehensive web application designed to provide farmers and agricultural enthusiasts with intelligent crop insights and essential farming information. The platform offers crop information databases, weather data, yield predictions, disease and pest management guides, and seasonal planting calendars. Built with Flask and SQLAlchemy, it serves as a digital companion for modern farming decisions with an intuitive web interface.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Template Engine**: Jinja2 templates with Bootstrap 5 dark theme for responsive UI
- **Styling**: Custom CSS with agricultural theme variables and Bootstrap integration
- **JavaScript**: Vanilla JavaScript for form validation, tooltips, and user interactions
- **Design Pattern**: Traditional server-side rendered pages with progressive enhancement

### Backend Architecture
- **Framework**: Flask web framework with modular route organization
- **Database ORM**: SQLAlchemy with declarative base for model definitions
- **Session Management**: Flask sessions with configurable secret keys
- **Error Handling**: Comprehensive logging system with configurable log levels
- **Deployment**: WSGI-ready with ProxyFix middleware for production environments

### Data Storage Solutions
- **Primary Database**: SQLite for development with PostgreSQL compatibility
- **Connection Pooling**: Configured with pool recycling and pre-ping for reliability
- **Models**: 
  - CropInfo: Stores comprehensive crop data including planting seasons and care instructions
  - UserQuery: Tracks user interactions and search patterns
- **Data Sources**: Static crop database with expandable structure for external API integration

### Authentication and Authorization
- **Session Security**: Environment-based secret key configuration
- **Current State**: No user authentication implemented (public access model)
- **Future Ready**: Database models support user tracking for potential authentication features

## External Dependencies

### Third-Party Services
- **Weather API**: Integration placeholder for external weather data services
- **CDN Resources**: 
  - Bootstrap CSS from Replit CDN with dark theme
  - Font Awesome for iconography
  - External JavaScript libraries for enhanced functionality

### API Integrations
- **Weather Service**: Configured for location-based weather data retrieval
- **Yield Prediction**: Mock prediction system ready for machine learning integration
- **Disease/Pest Database**: Static data structure prepared for external agricultural databases

### Development Dependencies
- **Flask**: Core web framework
- **SQLAlchemy**: Database ORM and migration support
- **Werkzeug**: WSGI utilities and middleware
- **Environment Configuration**: Support for DATABASE_URL and SESSION_SECRET environment variables