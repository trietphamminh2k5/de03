# De 03 - Flask User Management

Ung dung web nho su dung Python Flask voi bang user(id, name) (ho tro MySQL 8 qua Docker Compose va SQLite khi deploy cloud).

## Cach chay local
    pip install -r requirements.txt
    python app.py

Hoac chay bang Docker Compose:
    docker compose up -d --build

Truy cap: http://localhost:5001

## Cach deploy
- Khi push len nhanh main (hoac merge Pull Request), GitHub Actions se tu dong deploy len Render.com.
- Docker Hub image: trietphamminh2k5/de03-flask:latest
