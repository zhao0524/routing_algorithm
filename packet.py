class Packet:
    def __init__(self, packet_id, source, destination):
        self.id = packet_id
        self.source = source
        self.destination = destination
        self.path = []
        self.hop_count = 0
        self.accumulated_cost = 0.0
