# String Analysis REST API

A FastAPI-powered backend service that analyzes strings and stores their computed properties including length, palindrome status, unique characters, word count, SHA-256 hash, and character frequency map.

It also supports advanced filtering, natural language queries, and persistent storage via API operations.

## Features

- Analyze and store string properties
- Retrieve individual or filtered results
- Handle natural language filters like

“all single word palindromic strings”
- Delete stored entries
- Proper error handling and descriptive responses

## Tech Stack

Python 3.9+

FastAPI

Uvicorn

Hashlib

Datetime

Regex

## Project Setup (Local Development)
1. Clone the repository
git clone https://github.com/<your-username>/string-analysis-api.git
cd string-analysis-api

2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate   # macOS/Linux
venv\Scripts\activate      # Windows

3. Install dependencies
pip install fastapi uvicorn

 Run the server
uvicorn main:app --reload


Server runs at:
 http://127.0.0.1:8000

Swagger Docs:
 http://127.0.0.1:8000/docs

## Deployment on AWS (Ubuntu EC2 + Nginx + Systemd)

1. SSH into your EC2 instance
ssh -i <your-key.pem> ubuntu@<ec2-public-ip>

2. Install Python and Nginx
sudo apt update
sudo apt install python3-pip python3-venv nginx -y

3. Clone your repository
cd /home/ubuntu
git clone https://github.com/<your-username>/string-analysis-api.git
cd string-analysis-api
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

4. Create a Systemd service file
sudo nano /etc/systemd/system/fastapi.service

Then:

sudo systemctl daemon-reload
sudo systemctl start fastapi
sudo systemctl enable fastapi
sudo systemctl status fastapi

5. Configure Nginx
sudo nano /etc/nginx/sites-available/fastapi

sudo ln -s /etc/nginx/sites-available/fastapi /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

Now visit:
http://44.223.22.167
