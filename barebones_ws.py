import websockets
import asyncio

PORT = 9000

connected_users = set()

with open("file.html", "r") as file:
    PAGE = file.read()

async def process_request(connection, request):
    print(connection, "this was connection")
    print((request.headers), "request.headers printing done")
    upgrade_request = request.headers.get("Upgrade", "").lower()

    if upgrade_request == "websocket":
        print("websocket request recieved and very likely approved")
        return None
    else:
        response = connection.respond(200, PAGE)
        response.headers["Content-Type"] = "text/html; charset=utf-8"
        return response

async def echo(client):
    print(f"{client} just connected")
    connected_users.add(client)

    try:
        async for message in client:
            print(f"{client} message: {message}")
            for user in connected_users:
                if user != client:
                    await user.send(f'[{client}] : {message}')

    except websockets.exceptions.ConnectionClosed as e:
        print(f"{client} just disconnected")

async def main():
    async with websockets.serve(echo, "0.0.0.0", PORT, process_request=process_request):
        print(f"server now online at 0.0.0.0:{PORT}")
        await asyncio.Future()

asyncio.run(main())
