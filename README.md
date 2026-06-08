# ConnectMe - Ethical Hacking Training Platform

## ⚠️ WARNING - INTENTIONALLY VULNERABLE APPLICATION

**This is a deliberately insecure web application designed EXCLUSIVELY for ethical hacking training and educational purposes.**

### 🚨 CRITICAL SECURITY NOTICE

**DO NOT:**
- Deploy this application on production servers or public networks
- Use real user data or credentials on this system
- Connect this application to the internet without proper isolation
- Use this application for any purpose other than authorized security training

**PROPER USE:**
- Only run this in isolated, controlled laboratory environments
- Only use on local machines or dedicated training networks
- Only with explicit permission from all stakeholders
- For authorized cybersecurity education and penetration testing practice

**LEGAL DISCLAIMER:**
Unauthorized access to computer systems is illegal. This application is provided for educational purposes only. Users are responsible for ensuring they have proper authorization before testing any security vulnerabilities. The creators of this application assume no liability for misuse.

---

## 📋 Application Overview

ConnectMe is a social networking application built with Flask that intentionally contains security vulnerabilities commonly found in real-world web applications. It's designed as a platform for learning cybersecurity concepts and practicing ethical hacking techniques in a safe, controlled environment.

### Core Features

- **User Authentication & Profiles** - User registration, login, and profile management
- **Social Networking** - Follow/connect with other users
- **Feed & Posts** - Create, share, and interact with posts
- **Post Interactions** - Like and comment on posts
- **User Search** - Search and discover other users
- **File Uploads** - Upload profile pictures and backgrounds
- **API Endpoints** - RESTful API for various operations

---

## 🎯 Security Training Focus

This application intentionally contains multiple security vulnerabilities across various categories including:
- Authentication and session management
- Input validation and injection attacks
- Authorization and access control
- File upload and execution
- Information disclosure
- Cryptographic weaknesses

The vulnerabilities are embedded throughout the application code and endpoints to provide realistic scenarios for security training and testing.

---

## 🛠️ Setup & Installation

### Prerequisites
- Python 3.11+
- pip (Python package manager)
- Docker (optional, for containerized deployment)

### Local Installation

1. **Clone/Download the repository:**
   ```bash
   cd /path/to/ConnectMe
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   python app.py
   ```

5. **Access the application:**
   - Open your browser and navigate to `http://localhost:5000`
   - Default credentials: `username: root` / `password: root`

### Docker Deployment

ConnectMe includes a Dockerfile for local containerized deployment. ConnectMe is not available on Docker Hub and must be built locally.

**Prerequisites:** Ensure you have Docker installed for your platform before proceeding.

#### Step 1: Build the Image Locally

From the repository root directory, build the ConnectMe Docker image locally:

```bash
docker build -t connectme:latest .
```

This creates a local Docker image tagged as `connectme:latest`. This step is required before running the container.

#### Step 2: Running on Windows (Docker Desktop)

```bash
docker run -p 5000:5000 connectme:latest
```

Then access the application at `http://localhost:5000`

#### Running on Mac (Docker Desktop)

```bash
docker run -p 5000:5000 connectme:latest
```

Then access the application at `http://localhost:5000`

#### Running on Linux

```bash
docker run -p 5000:5000 connectme:latest
```

Then access the application at `http://localhost:5000`

Or, if you need to run as root or with specific permissions:

```bash
sudo docker run -p 5000:5000 connectme:latest
```

#### Running in the Background

To run the container in detached mode:

```bash
docker run -d -p 5000:5000 --name connectme connectme:latest
```

View logs:
```bash
docker logs connectme
```

Stop the container:
```bash
docker stop connectme
```

Remove the container:
```bash
docker rm connectme
```

---

## 📁 Project Structure

```
vuln-app/
├── app.py                 # Main Flask application with vulnerable code
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
├── static/
│   ├── css/
│   │   └── style.css    # Application styling
│   ├── js/
│   │   └── main.js      # Frontend JavaScript
│   ├── images/          # Static images
│   └── uploads/         # User-uploaded files
├── templates/           # Jinja2 HTML templates
│   ├── base.html        # Base template
│   ├── login.html       # Login page
│   ├── register.html    # Registration page
│   ├── feed.html        # Main feed page
│   ├── profile.html     # User profile page
│   ├── dashboard.html   # Dashboard page
│   ├── search_users.html # User search page
│   └── api_docs.html    # API documentation
└── README.md            # This file
```

---

## 📚 Educational Resources

This application teaches the following OWASP Top 10 concepts:
- A01:2021 - Broken Access Control
- A02:2021 - Cryptographic Failures
- A03:2021 - Injection
- A04:2021 - Insecure Design
- A05:2021 - Security Misconfiguration
- A06:2021 - Vulnerable and Outdated Components
- A07:2021 - Identification and Authentication Failures
- A08:2021 - Software and Data Integrity Failures
- A09:2021 - Logging and Monitoring Failures
- A10:2021 - Server-Side Request Forgery

---

## 🚀 Best Practices for Use

1. **Isolation:**
   - Run on a completely isolated network
   - Use a virtual machine or dedicated lab environment
   - Never expose to the internet

2. **Monitoring:**
   - Set up logging to observe attack attempts
   - Take screenshots/notes of successful exploitations
   - Document the attack vectors you discover

3. **Learning:**
   - Understand each vulnerability before attempting to exploit it
   - Research the fixes for each vulnerability
   - Try to patch vulnerabilities and test your fixes

4. **Ethics:**
   - Only practice on authorized systems
   - Never use techniques learned here on production systems without permission
   - Respect the law and ethical guidelines

---

## 📖 Further Learning

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [OWASP Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)
- [HackTheBox](https://www.hackthebox.com/) - Practice hacking challenges
- [TryHackMe](https://tryhackme.com/) - Interactive cybersecurity training
- [PortSwigger Web Security Academy](https://portswigger.net/web-security)

---

## 📄 License

This educational material is provided as-is for training purposes.

---

## ⚖️ Legal Disclaimer

**By using this application, you acknowledge that:**
- This application is provided for educational and authorized testing purposes only
- Unauthorized access to computer systems is illegal under various laws including the Computer Fraud and Abuse Act (CFAA)
- The developer(s) assume no liability for any misuse, illegal activities, or damage caused by this application
- Users are solely responsible for ensuring they have proper authorization before performing any security testing
- This tool should only be used in controlled, authorized environments

---

## 🤝 Contributing

This is an educational project. Suggestions for additional vulnerable features or improvements to the learning experience are welcome.

---

**Last Updated:** 2026-06-08  
**Version:** 1.0  
