# Docker setup for the Travelodge scraper

Already done (files in this folder): Dockerfile, requirements.txt, .dockerignore, .gitignore.
Left for you: install WSL and Docker Desktop (both need an administrator prompt), then build and run.

## 1. Install WSL (about 10 min plus a restart)
Open PowerShell **as administrator** (Start > type PowerShell > right-click > Run as administrator):

    wsl --install

Accept the prompt, wait for it to finish, then **restart the PC**.

## 2. Install Docker Desktop (about 10 min)
- Download "Docker Desktop for Windows" from https://www.docker.com/products/docker-desktop/
- Run the installer, keep "Use WSL 2" ticked, accept the admin prompt.
- Open Docker Desktop once and accept its terms. Wait until it says "Engine running".

Check it works (normal PowerShell):

    docker --version
    docker run hello-world

## 3. Build and run the scraper (5 min)
    cd "D:\Projects\Personal\Working on It\VistaLinkPrep"
    docker build -t travelodge-scraper .
    docker run --rm travelodge-scraper

You should see: status: 200 / found prices: True / saved travelodge.json

To get the JSON file out of the container onto your PC:

    docker run --rm -v "${PWD}:/out" -w /out travelodge-scraper python /app/travelodge.py

## What each word means
- **Image**: a frozen package of Python + httpx + your script (made by `docker build`).
- **Container**: one running copy of that image (made by `docker run`).
- **Dockerfile**: the recipe for the image. Read it, every line is commented.
- `-t travelodge-scraper`: the name you give the image.
- `--rm`: delete the container when it finishes.
- `-v "${PWD}:/out"`: share this folder with the container, so files it writes appear here.

## Why it matters
"It works on my machine" goes away: anyone with Docker gets the same Python version and libraries.
