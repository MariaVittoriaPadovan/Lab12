import networkx as nx
from networkx.classes import neighbors

from database.dao import DAO


FATTORE_DIFFICOLTA= {'facile': 1.0, 'media': 1.5, 'difficile': 2.0} #mi serve per dopo
#ho già associato una difficoltà ad un valore

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        # TODO
        # !definisci SEMPRE dizionari/liste che riempirai dopo! (consiglio)

        self.rifugi= None
        self.connessioni = None
        self.G = nx.DiGraph()


    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei rifugi considerando solo le connessioni con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_difficolta"
        """
        # TODO

        self.rifugi= DAO.get_all_rifugi(year)
        self.connessioni= DAO.get_connessioni(self.rifugi, year)

        self.G.clear()

        self.G.add_nodes_from(self.rifugi.values()) #i miei nodi sono definiti solo dai miei oggetti rifugio

        for c in self.connessioni.values():
            r1, r2 = c.r1, c.r2 #i miei oggetti rifugio
            peso= self._calcola_peso(c) #funzione che definisco io sotto

            if peso is not None:
                self.G.add_edge(r1, r2, weight=peso) #calcolo l'arco tra i due nodi a cui dò un peso


    def _calcola_peso(self, connessione): #funzione definita da me
        try:
            distanza = float(connessione.distanza) #prendo la distanza di quella specifica connessione
        except Exception:
            return None

        difficolta= connessione.difficolta
        if difficolta not in FATTORE_DIFFICOLTA:
            return None

        fattore= FATTORE_DIFFICOLTA[difficolta]

        return distanza * fattore


    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        # TODO

        #ottengo una lista di tutti i pesi del mio grafo e poi calcolo il minore e il maggiore

        pesi= [d['weight'] for _,_,d in self.G.edges(data=True)]
        '''ciclo tutti gli edges del mio grafo ma self.G.edges(data=True) mi tira fuori tre elementi
        (nodo di partenza, nodo di arrivo, peso dell'arco tra i due nodi)
        se scrivo _,_,d sto dicendo che non mi interessa il valore dei primi due, mi interessa solo
        il valore del peso
        sta facendo il ciclo di tutti gli edges ritornando solo il pesoo, scartando tutto il resto'''

        if not pesi: #se in pesi non c'è nulla
            return None, None

        return min(pesi), max(pesi)


    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        # TODO

        minori= sum(1 for _,_,d in self.G.edges(data=True) if d['weight'] < soglia)
        '''
        ciclo su tutti gli edges del mio grafo, considero solo i pesi, se i pesi sono minori del valore soglia
        allora sommo uno, se sono maggiori allora non li considero
        '''
        maggiori = sum(1 for _, _, d in self.G.edges(data=True) if d['weight'] > soglia)

        return minori, maggiori


    """Implementare la parte di ricerca del cammino minimo"""
    # TODO

    def shortest_path_recursive(self, soglia):
        self.sol_best_edges= [] #definisco la mia soluzione migliore come lista vuota
        self.best_cost= float('inf') #sto dando un valore molto grande al mio miglior prezzo, così confronto senza problemi

        for n in self._get_nodes(): #considero tutti i possibili nodi di partenza
            partial= [n] # =partial_nodes   ha come unico elemento inizialmente il mio nodo di partenza
            partial_edges= []

            self._ricorsione(partial, partial_edges, soglia) #lancio la ricorsione su tutti i nodi di partenza

        return self.sol_best_edges


    def _get_nodes(self):
        return self.G.nodes()


    def _ricorsione(self, partial_nodes, partial_edges, soglia):

        if partial_edges:
            cost=self._compute_weight_path(partial_edges)

            if cost >= self.best_cost: #conclusione
                return

        n_last= partial_nodes[-1]  #prendo il mio ultimo nodo che sarà il mio nodo di partenza per fare la ricorsione
        neighs= self._get_admissible_neighbs(n_last, partial_nodes, soglia)

        for v in neighs:
            edge_attr= self.G.get_edge_data(n_last, v)  #prendo il peso
            partial_nodes.append(v)
            partial_edges.append(n_last, v, edge_attr)

            self._ricorsione(partial_nodes, partial_edges, soglia) #rilancio la ricorsione con i valori aggiornati

            #rimuovo l'ultimo elemento aggiunto
            partial_edges.pop()
            partial_nodes.pop()


    def _compute_weight_path(self, edges):

        total= 0

        for _, _, attr in edges:
            if attr: #se d esiste, quindi se c'è un valore
                total += float(attr.get('weight', 0.0))

        return total


    def _get_admissible_neighbs(self, node, partial_nodes, soglia):
        '''faccio un metodo per vedere quali nodi sono ammissibili nella procedura,
        elimino quelli che o superano la soglia, o li ho già visitati
        metodo per fare tutte le verifiche per vedere tutti i nodi possibili collegati al mio nodo di partenza'''

        neighs= []

        for v in self.G.neighbors(node): #ciclo tutti i vicini al nodo che ho passato da parametro
            #verifiche
            if v in partial_nodes: #se ho già esplorato il nodo v vicino a node
                continue #passo oltre alle prossime verifiche, perché v non è valido

            attr= self.G.get_edge_data(node, v)  #ottengo il peso di quello specifico arco (v è il nodo di arrivo, uno dei possibili nodi di arrivo)

            if not attr: #se il peso non esiste
                continue

            w= attr.get('weight', None) #se non riesco a prendere il peso o non esiste mi restituisce None di default

            if w is None: #se il peso è nullo
                continue

            if w > soglia: #se il peso è maggiore del valore soglia
                neighs.append(v)

        return neighs


    def shortest_path_dijkstra(self, soglia):
        """"
        Restituisce la lista di nodi del cammino minimo (somma dei pesi minima) il cui percorso è fatto solo da archi
        con peso >soglia (usa funzioni di NetworkX (Dijkstra)). Se non esiste alcun percorso valido restituisce [].
        :param soglia: il cammino minimo individuato deve essere fatto da archi il cui peso deve essere >soglia
        :return: il cammino minimo come lista di archi [(u,v,attr), ...] oppure []
        """
        # sottografo con soli archi validi
        edges_ok = [(u, v) for u, v, attr in self.G.edges(data=True) if attr.get('weight', 0.0) > soglia] #verifica per vedere tutti i collegamenti ok, validi
        if not edges_ok: #se non ci sono collegamenti validi
            return []

        H = self.G.edge_subgraph(edges_ok).copy() #creo un grafo con solo gli archi che mi servono
        nodes = list(H.nodes)
        if len(nodes) < 2: #escludo tutti i collegamenti minori di 2
            return []

        best_cost = float('inf')
        best_edges = []

        for src in nodes: #src è il grafo di partenza
            lengths, paths = nx.single_source_dijkstra(H, src, weight='weight')
            for dst, cost in lengths.items(): #dst = nodi di arrivo
                if src.id >= dst.id or cost >= best_cost:
                    continue
                path_nodes = paths.get(dst)
                if not path_nodes or len(path_nodes) < 3:
                    continue
                # converti nodi -> archi con attributi
                edges_list = []
                for u, v in zip(path_nodes, path_nodes[1:]):
                    attr = H.get_edge_data(u, v) or self.G.get_edge_data(u, v)
                    edges_list.append((u, v, attr))
                best_cost = cost
                best_edges = edges_list

        return best_edges



