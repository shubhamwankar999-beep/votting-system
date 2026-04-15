# BharatVote - Digital Democracy Platform

## Project Overview
BharatVote is a premium, secure, and transparent digital voting system designed for the digital-first Bharat. It leverages modern web technologies to provide a high-performance voting experience while maintaining the highest standards of data integrity and user privacy.

## Features
- **Secure Voter Registration**: Integrated identity verification simulation.
- **Voter Authentication**: Secure login gateway with password hashing.
- **One-Vote Constraint**: Cryptographically ensures each voter can cast only one vote.
- **Real-time Analytics Dashboard**: Live election metrics and vote distribution visualization for administrators.
- **Premium UI/UX**: State-of-the-art glassmorphism design, fluid animations, and custom notification systems.
- **Robust Persistence**: Powered by MongoDB for scalable and reliable data storage.

## Technology Stack
- **Backend**: Python / Flask
- **Database**: MongoDB (via Pymongo)
- **Frontend**: HTML5, Vanilla CSS3 (Glassmorphism), Vanilla JavaScript (ES6+)
- **Configuration**: Environment-based (.env)

## System Architecture
1. **Frontend**: Communicates with the Flask API via JSON.
2. **API**: Handles authentication, registration, and vote processing.
3. **Database**: Stores voter profiles and vote counts securely.

## Administrator Credentials
- **Voter ID**: `ADMIN123`
- **Password**: `adminpass`
