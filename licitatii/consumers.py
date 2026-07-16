import json
from channels.generic.websocket import AsyncWebsocketConsumer


class LicitatieConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer pentru o licitație specifică.
    Toți utilizatorii conectați pe pagina licitației primesc:
    - preț actualizat live
    - ofertă nouă (sumă + bidder anonim/vizibil)
    - extensie anti-sniping (end_time actualizat)
    - finalizare licitație
    """

    async def connect(self):
        self.licitatie_id = self.scope['url_route']['kwargs']['pk']
        self.group_name = f'licitatie_{self.licitatie_id}'

        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name,
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name,
        )

    # Nu acceptăm mesaje de la client (ofertele se trimit prin POST)
    async def receive(self, text_data=None, bytes_data=None):
        pass

    # ── Handler-e pentru mesaje din channel layer ──────────

    async def oferta_noua(self, event):
        """Primită când cineva plasează o ofertă."""
        await self.send(text_data=json.dumps({
            'tip': 'oferta_noua',
            'pret_curent': event['pret_curent'],
            'suma': event['suma'],
            'bidder': event['bidder'],
            'numar_oferte': event['numar_oferte'],
            'end_time': event['end_time'],
        }))

    async def licitatie_finalizata(self, event):
        """Primită când licitația se încheie."""
        await self.send(text_data=json.dumps({
            'tip': 'licitatie_finalizata',
            'pret_final': event['pret_final'],
            'castigator': event['castigator'],
        }))

    async def anti_sniping(self, event):
        """Primită când se extinde timpul prin anti-sniping."""
        await self.send(text_data=json.dumps({
            'tip': 'anti_sniping',
            'end_time': event['end_time'],
        }))
