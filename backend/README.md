# Backend: Phase 1

A very small FastAPI application with six endpoints.

## 1. Run it on macOS or Linux

You need Python 3.12 or a later version.

Create a virtual environment. It keeps the packages of this project apart from other projects.

```bash
cd backend
```

```bash
python3 -m venv .venv
```

Activate the virtual environment. Do this in each new terminal.

```bash
source .venv/bin/activate
```

Install the dependencies.

```bash
pip install -r requirements.txt
```

Start the server.

```bash
uvicorn app.main:app --reload
```

The server listens on `http://127.0.0.1:8000`. `--reload` restarts it after a code change.

To stop the server, press `Ctrl+C` in its terminal. To leave the virtual environment, run `deactivate`.

## 2. Test it with curl

Run these commands in a second terminal. The option `-i` shows the status and the headers.

```bash
curl -i http://127.0.0.1:8000/
```

```bash
curl -i http://127.0.0.1:8000/health
```

```bash
curl -i http://127.0.0.1:8000/api/info
```

```bash
curl -i http://127.0.0.1:8000/api/items
```

Create an item. The expected status is `201`.

```bash
curl -i -X POST http://127.0.0.1:8000/api/items -H "Content-Type: application/json" -d '{"name": "keyboard", "price": 49.99}'
```

Read the item. The expected status is `200`.

```bash
curl -i http://127.0.0.1:8000/api/items/1
```

Read an item that does not exist. The expected status is `404`.

```bash
curl -i http://127.0.0.1:8000/api/items/999
```

Send incorrect data. The expected status is `422`.

```bash
curl -i -X POST http://127.0.0.1:8000/api/items -H "Content-Type: application/json" -d '{"name": "", "price": -5}'
```

You can also open `http://127.0.0.1:8000/docs` in a browser. FastAPI makes this page from the code.

## 3. The parts, and why you need them

| Part | What it does | Why you need it |
|---|---|---|
| Uvicorn | The web server. It opens a port and reads HTTP from the network. | FastAPI cannot listen on a network by itself. |
| FastAPI | Selects the correct function for the method and path. | You write functions, not HTTP parsers. |
| Pydantic | Checks the input data against a model. | Never trust data from a client. |
| `items` list | Holds the items in memory. | It gives you data without a database. |
| `requirements.txt` | Lists the packages with exact versions. | Each machine installs the same versions. |
| `Dockerfile` | Describes how to build a container. | The application runs the same way on each machine. |

## 4. How a request reaches FastAPI

This is the path of `curl http://127.0.0.1:8000/api/items/1`:

1. `curl` reads the address `127.0.0.1` and the port `8000` from the URL.
2. `curl` opens a TCP connection to that address and port.
3. `curl` sends text: `GET /api/items/1 HTTP/1.1`, then the headers.
4. The operating system gives the connection to the program that listens on port 8000: Uvicorn.
5. Uvicorn changes the text into a Python structure. The standard for this structure is ASGI.
6. FastAPI finds the route `GET /api/items/{item_id}`.
7. FastAPI changes `"1"` into the integer `1` and calls `get_item`.
8. FastAPI changes the result into JSON.
9. Uvicorn sends the status line, the headers and the JSON back on the same connection.

Run `curl -v` to see the connection and the headers.

In the command `uvicorn app.main:app`:

- `app.main` is the file `app/main.py`.
- `app` after the colon is the FastAPI object in that file.

## 5. IP addresses, ports and localhost

- An **IP address** identifies a network interface on a machine.
- A **port** is a number from 1 to 65535. It identifies one program on that address.
- **localhost** is the name of your own machine. It usually means `127.0.0.1` (IPv4) or `::1` (IPv6).
- Only one program at a time can listen on the same address and port.

### 127.0.0.1 and 0.0.0.0

These two values are important when a server *listens*.

| Listen address | Who can connect |
|---|---|
| `127.0.0.1` | Only programs on the same machine. This is the Uvicorn default. |
| `0.0.0.0` | Any machine that can reach one of the IPv4 interfaces of your machine. |

`0.0.0.0` means "all IPv4 interfaces". It is not an address that you connect to. Use `127.0.0.1` in `curl`.

Warning: `0.0.0.0` can show your server to other devices on your Wi-Fi network.

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Then another device on the same network can use `http://<IP of your Mac>:8000`. This command shows the IP on Wi-Fi:

```bash
ipconfig getifaddr en0
```

A container and a cloud server must listen on `0.0.0.0`. The requests come from outside.

If the port is in use, find the program:

```bash
lsof -i :8000
```

## 6. Run it in Docker (later)

Start Docker, then build the image in the `backend` folder.

```bash
docker build -t learning-backend .
```

```bash
docker run --rm -p 8000:8000 learning-backend
```

`-p 8000:8000` connects port 8000 of your machine to port 8000 of the container.

## 7. Deploy to Render

Do these steps when you are ready:

1. Push the repository to GitHub.
2. In Render, create a **Web Service** and select the repository.
3. Enter these settings:

| Setting | Value |
|---|---|
| Root Directory | `backend` |
| Language | Python 3 |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Health Check Path | `/health` |
| Environment variable | `PYTHON_VERSION` = `3.12.8` |

How it works:

1. Render copies your code and runs the build command.
2. Render runs the start command and gives the port in `PORT`.
3. Render accepts HTTPS from the internet and forwards the requests to your server. You do not configure TLS.
4. Render calls the health check path to see that the new version works.

Limits:

- The `items` list is empty again after each restart or deploy.
- Each instance has its own list.
- A free service can stop when it gets no requests. The next request then takes longer.
- The API has no authentication. Each person who has the URL can add items. Send test data only.

Render can change its settings and plans. Read the current Render documentation before you deploy.
