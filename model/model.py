import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        # TODO

        self.G = nx.Graph()
        self._id_map = {}  # id → Rifugio

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei rifugi considerando solo le connessioni con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_difficolta"
        """
        # TODO

        self.G.clear()
        self._id_map.clear()

        rifugi = DAO.get_all_rifugi()
        for r in rifugi:
            self._id_map[r.id] = r

        connessioni = DAO.get_connessione_per_anno(year)

        fattore_difficolta = {
            "facile": 1,
            "media": 1.5,
            "difficile": 2
        }

        for c in connessioni:
            r1 = self._id_map[c["id_rifugio1"]]
            r2 = self._id_map[c["id_rifugio2"]]

            peso = float(c["distanza"]) * fattore_difficolta[c["difficolta"]]

            self.G.add_edge(r1, r2, weight=peso)

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        # TODO

        peso_min = float("inf") #peso_min=infinito, qualunque peso reale troverò sarà sicuramente più piccolo di infinito
        peso_max = float("-inf")

        for u, v, data in self.G.edges(data=True): #data è un dizionario che contiene tutti gli attributi associati a quell’arco

            peso= data["weight"]

            if peso < peso_min:
                peso_min = peso

            if peso > peso_max:
                peso_max = peso

        return peso_min, peso_max

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        # TODO

        numero_archi_minori = 0
        numero_archi_maggiori = 0

        for nodo1, nodo2, data in self.G.edges(data=True):
            peso = data["weight"]

            if peso < soglia:
                numero_archi_minori = numero_archi_minori + 1

            if peso > soglia:
                numero_archi_maggiori = numero_archi_maggiori + 1

        return numero_archi_minori, numero_archi_maggiori

    """Implementare la parte di ricerca del cammino minimo"""
    # TODO

    def get_cammino_minimo(self, soglia):
        Gf = nx.Graph() #costruisco un nuovo grafo

        #scorro tutti gli archi del grafo originale G, tengo solo quelli con peso maggiore
        #della soglia e li inserisco nel nuovo grafo filtrato Gf
        for u, v, data in self.G.edges(data=True):
            if data["weight"] > soglia:
                Gf.add_edge(u, v, weight=data["weight"])

        cammino_migliore = []
        peso_migliore = float("inf") #inizializzo a +infito per poter confrontare senza problemi

        for nodo in Gf.nodes: #nodo di partenza, ogni nodo viene considerato come possibile sorgente
            distanze, percorsi = nx.single_source_dijkstra(Gf, nodo, weight="weight")
            '''
            Dijkstra calcola:
                distanze ->è un dizionario che dice peso totale minimo dalla sorgente a ogni nodo
                percorsi->è un dizionario che dice qual è il cammino minimo per arrivare dalla sorgente a ogni nodo
            '''

            for destinazione, cammino in percorsi.items(): #scorro tutti i cammini minimi che partono dalla sorgente
                if len(cammino) >= 3:   #almeno 2 archi(3 nodi)
                    peso = distanze[destinazione]

                    if peso < peso_migliore:
                        peso_migliore = peso
                        cammino_migliore = cammino

        return cammino_migliore


