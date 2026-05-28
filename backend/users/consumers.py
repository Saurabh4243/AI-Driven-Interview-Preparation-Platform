import json
from channels.generic.websocket import AsyncWebsocketConsumer

class AdminConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_group_name = 'admin_updates'

        # Join admin room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'message': 'Connected to admin real-time updates.'
        }))

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    # Receive broadcast message
    async def admin_message(self, event):
        event_type = event.get('event_type')
        payload = event.get('payload')

        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'type': event_type,
            'payload': payload
        }))
