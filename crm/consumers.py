# Third Party
from channels.generic.websocket import AsyncJsonWebsocketConsumer


class KanbanConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.group_name = "kanban_board"

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive_json(self, content, **kwargs):
        """
        At the moment we only send signals to frontend
        """
        pass

    async def kanban_event(self, event):
        """
        Handler called by group_send(type="kanban_event").
        """
        await self.send_json(event["data"])
