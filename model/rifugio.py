from dataclasses import dataclass

@dataclass
class Rifugio:
    id: int
    nome: str
    localita: str
    altitudine: int
    capienza: int
    aperto: bool

    def __str__(self):
        return f"[{self.id}] {self.nome} ({self.localita})"


    def __hash__(self): #fondamentale per poter mettere l'oggetto rifugio come chiave del dizionario
        return hash(self.id)