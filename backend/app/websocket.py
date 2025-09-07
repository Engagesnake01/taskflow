from fastapi import WebSocket
from typing import Dict, List
import json

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[int, WebSocket] = {}

    async def connect(self, websocket: WebSocket, user_id: int):
        await websocket.accept()
        self.active_connections[user_id] = websocket
        print(f"User {user_id} connected via WebSocket")

    def disconnect(self, websocket: WebSocket, user_id: int):
        if user_id in self.active_connections:
            del self.active_connections[user_id]
        print(f"User {user_id} disconnected from WebSocket")

    async def send_personal_message(self, message: str, user_id: int):
        if user_id in self.active_connections:
            websocket = self.active_connections[user_id]
            await websocket.send_text(message)

    async def broadcast(self, data: dict):
        message = json.dumps(data)
        disconnected_users = []
        
        for user_id, websocket in self.active_connections.items():
            try:
                await websocket.send_text(message)
            except Exception as e:
                print(f"Error sending message to user {user_id}: {e}")
                disconnected_users.append(user_id)
        
        # Remove disconnected users
        for user_id in disconnected_users:
            del self.active_connections[user_id]

    async def send_to_project_members(self, message: dict, project_id: int, user_ids: List[int]):
        """Send message to specific users in a project"""
        message_str = json.dumps(message)
        for user_id in user_ids:
            if user_id in self.active_connections:
                try:
                    await self.active_connections[user_id].send_text(message_str)
                except Exception as e:
                    print(f"Error sending project message to user {user_id}: {e}")

    def get_connected_users(self) -> List[int]:
        return list(self.active_connections.keys())

    def is_user_connected(self, user_id: int) -> bool:
        return user_id in self.active_connections