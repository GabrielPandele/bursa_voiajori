# Voiajori Community Platform

This repository contains a minimal, demo version of the "Voiajori" web platform, dedicated to the community of racing pigeon breeders. The full project is a modular Django application that enables user management, pigeon records, online auctions, real-time notifications, and a social feed for member interaction.

## Project Overview

**Voiajori** is designed to help pigeon breeders manage their birds, participate in auctions, and interact with the community. The platform includes:

- User registration, authentication, and profile management
- Pigeon management (records, documents, images)
- Online auctions with real-time notifications
- Social feed and community features
- Automated tasks for auction management
- Modular Django architecture for scalability

## About This Repository

This repository contains only a basic, non-production subset of the original codebase. It is intended for demonstration and educational purposes only. Sensitive business logic, production settings, and private data are **not** included. The code here is not intended for direct reuse in production environments.

### What is Included
- Project structure and basic Django app skeletons
- Example models, views, and templates (simplified)
- Sample configuration files (with sensitive data removed)
- Management command stubs

### What is Not Included
- Database files, media, or user data
- Full business logic for auctions, notifications, or user management
- Any production secrets, credentials, or private information
- Complete templates or static files

## Getting Started

1. Clone the repository
2. Create a virtual environment and install dependencies (`pip install -r requirements.txt`)
3. Copy `.env.example` to `.env` and fill in your own values for production or development
4. Run migrations and start the development server (`python manage.py migrate && python manage.py runserver`)

## Deployment

- Use `.env` to store secrets and production configuration.
- Set `DJANGO_DEBUG=False` for production.
- Configure `DJANGO_ALLOWED_HOSTS` with your domain names.
- Use PostgreSQL by setting `DJANGO_DB_ENGINE=django.db.backends.postgresql` and the related DB credentials.
- Set `REDIS_URL` when using Channels in production.
- Use SMTP email backend in production by setting `DJANGO_EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend` and SMTP credentials.
- Run `python manage.py collectstatic --noinput` before deploying.

## License

See the LICENSE file for details. This code is provided for demonstration only and may not be reused as-is in other projects.

## Contact
 [LinkedIn](https://www.linkedin.com/in/marian-gabriel-pandele-09951630b/) | [Email](mailto:pandelegabriel0705@gmail.com)
