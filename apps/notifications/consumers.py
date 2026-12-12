from channels.generic.websocket import AsyncJsonWebsocketConsumer

from .services import group_name


class NotificationConsumer(AsyncJsonWebsocketConsumer):
    """Server-to-client push of a user's own notifications."""

    async def connect(self):
        user = self.scope.get("user")
        if user is None or not user.is_authenticated:
            await self.close(code=4401)
            return
        self.group = group_name(user.pk)
        await self.channel_layer.group_add(self.group, self.channel_name)
        await self.accept()
        await self.send_json({"type": "connected"})

    async def disconnect(self, code):
        group = getattr(self, "group", None)
        if group:
            await self.channel_layer.group_discard(group, self.channel_name)

    async def receive_json(self, content, **kwargs):
        """Clients do not send anything; ignore."""

    async def notify_message(self, event):
        await self.send_json(
            {"type": "notification", "notification": event["notification"]}
        )
