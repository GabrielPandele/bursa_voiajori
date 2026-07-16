import json
from channels.generic.websocket import AsyncWebsocketConsumer


class NotificariConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer pentru notificări personale.
    Fiecare user autentificat primește notificări instant
    pe un canal personal (group = user_{id}).
    """

    async def connect(self):
        user = self.scope.get('user')
        if not user or user.is_anonymous:
            await self.close()
            return

        self.group_name = f'notificari_user_{user.id}'

        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name,
        )
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, 'group_name'):
            await self.channel_layer.group_discard(
                self.group_name,
                self.channel_name,
            )

    async def receive(self, text_data=None, bytes_data=None):
        pass

    # ── Handler pentru notificare nouă ─────────────────────

    async def notificare_noua(self, event):
        """Trimite notificarea către client."""
        await self.send(text_data=json.dumps({
            'tip': 'notificare_noua',
            'id': event['id'],
            'notif_tip': event['notif_tip'],
            'titlu': event['titlu'],
            'mesaj': event['mesaj'],
            'url': event['url'],
            'icon': event['icon'],
            'created_at': event['created_at'],
            'necitite': event['necitite'],
        }))
