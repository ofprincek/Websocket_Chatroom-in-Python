import websockets
import asyncio
import json

PORT = 9000

connected_users = set()

with open("/home/ofprincek/Downloads/chat_ws.html", "r") as file:
    PAGE = file.read()


async def process_request(connection, request):

    upgrade_request = request.headers.get("Upgrade", "").lower()

    if upgrade_request == "websocket":
        return None
    
    else:
        response = connection.respond(200, PAGE)
        response.headers["Content-Type"] = "text/html; charset=utf-8"
        return response


async def echo(connection):
    global connected_users
    disconnected= set()
    name_of_user="unknown"

    connected_users.add(connection)

    try:

        async for message in connection:

            try:

                rcvd_msg= json.loads(message)
                name_of_user=rcvd_msg.get("user", "?")

                if rcvd_msg.get("type") == "join" :
                    print(f"[server] {name_of_user} joined.")

                elif rcvd_msg.get("type") == "chat" :
                    print(f"{name_of_user} : {rcvd_msg.get('text', '')}")

                else:
                    print(f"[raw] {message}")

            except (json.JSONDecodeError, AttributeError):
                print(f"[raw] : {message}")

            for i in connected_users:
                try:
                    await i.send(message)
                except websockets.exceptions.ConnectionClosed:
                    disconnected.add(i)

        connected_users-=disconnected


    except websockets.exceptions.ConnectionClosed as e:
        print(f"{name_of_user} disconnected")

    finally:
        print(f"{name_of_user} disconnected")
        connected_users.discard(connection)

async def main():
    async with websockets.serve(echo, "0.0.0.0", PORT, process_request=process_request):
        print(f"server now online at 0.0.0.0:{PORT}")
        await asyncio.Future()

asyncio.run(main())
