import networkx as nx

from database.dao import DAO


class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        # TODO
        self.G=nx.Graph()
        self.magazzini={}

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        # TODO
        #recuperiamo le rotte dal database
        rotte=DAO.get_rotte_anno(year)

        magazzini_list=DAO.get_all_magazzini()
        self.magazzini= {m['id']: m for m in magazzini_list}
        self.G=nx.Graph()

        #definiamo i fattori delle tipologie di strada
        fattori={                 # facciamo il dizionario per evitare di scrivere if e elif
                'autostrada': 1,
                 'statale': 1.5,
                 'sterrata':2
        }

        #aggiungiamo le rotte al grafo
        for rotta in rotte:
            id1=rotta['id_magazzino1']
            id2=rotta['id_magazzino2']
            distanza=float(rotta['distanza'])
            tipo_strada=rotta['tipo_strada'].strip().lower() # lower trasforma tutte le lettere in minuscolo

            fattore=fattori[tipo_strada]

            peso=distanza * fattore

            self.G.add_edge(id1, id2, weight=peso)  # aggiungiamo il primo magazzino , il secondo , creiamo il collegamento tra loro , associamo all arco il suo peso
            #(Non dobbiamo utilizzare add_node() perché NetworkX crea automaticamente i nodi quando aggiungiamo un arco)

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        # TODO
        pesi=[]
        for nodo1, nodo2 , dati in self.G.edges(data=True):  #data=True serve per ottenere anche le informazioni associate agli archi
            peso=dati['weight']
            pesi.append(peso)

        if len(pesi)==0:
            return None,None

        peso_min=min(pesi)
        peso_max=max(pesi)

        return peso_min,peso_max

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        # TODO
        minori=0
        maggiori=0

        for nodo1,nodo2 , dati in self.G.edges(data=True):
            peso=dati['weight']

            if peso < soglia:
                minori+=1

            elif peso > soglia:
                maggiori+=1
        # gli archi con il peso esattamente uguale alla soglia non devono essere conteggiati
        return minori,maggiori


    """Implementare la parte di ricerca del cammino minimo"""
    # TODO
    # metodo 1 : networkx
    def  get_shortest_path(self,soglia):

        #creiamo un grafo temporaneo
        G_filtrato=nx.Graph()

        #aggiungiamo i nodi
        G_filtrato.add_nodes_from(self.G.nodes())

        #aggiungiamo solamente archi con peso> soglia
        for nodo1,nodo2,dati in self.G.edges(data=True):
            peso=dati['weight']
            if peso > soglia:
                G_filtrato.add_edge(nodo1, nodo2, weight=peso)

        cammino_migliore=[]
        peso_minimo=float('inf')

        #consideriamo tutte le coppie di nodi
        nodi= list(G_filtrato.nodes())

        for i in range(len(nodi)):
            for j in range(i+1,len(nodi)):

                partenza=nodi[i]
                arrivo=nodi[j]

                G_temp=G_filtrato.copy()

                #rimuoviamo l'eventuale arco diretto per obbligare
                #il persorso ad avere almeno due archi
                if G_temp.has_edge(partenza,arrivo):
                    G_temp.remove_edge(partenza,arrivo)

                try:
                    #cerchiamo il cammino minimo
                    cammino=nx.shortest_path(
                        G_temp,
                        source=partenza,
                        target=arrivo,
                        weight='weight'
                    )

                    # calcoliamo il peso totale del cammino
                    peso_totale=nx.path_weight(G_temp,
                                               cammino,
                                               weight='weight')

                    #controlliamo se è il cammino minore
                    if peso_totale < peso_minimo:
                        peso_minimo=peso_totale
                        cammino_migliore=cammino

                except nx.NetworkXNoPath:
                    continue

        return cammino_migliore

    # tecnica 2:ricerca del cammino minimo con algoritmo ricorsivo
    def shortest_path_ricorsivo(self,soglia):
        self.cammino_migliore=[]
        self.peso_minimo=float('inf')

        G_filtrato=nx.Graph()
        for nodi1, nodo2, dati in self.G.edges(data=True):
            if dati['weight']  > soglia:
                G_filtrato.add_edge(nodi1, nodo2, weight=dati['weight'])

        for nodo in G_filtrato.nodes():
            self._ricorsione(G_filtrato,[nodo],0.0)

        return self.cammino_migliore

    def _ricorsione(self,grafo,parziale,peso_corrente):
        if peso_corrente >= self.peso_minimo:
            return

        if len(parziale)>=3:
            self.peso_minimo=peso_corrente
            self.cammino_migliore=list(parziale)
            return

        ultimo=parziale[-1]
        for vicino in grafo.neighbors(ultimo):
            if vicino not in parziale:
                peso_arco= grafo[ultimo][vicino]['weight']
                parziale.append(vicino)
                self._ricorsione(grafo,parziale, peso_corrente + peso_arco)
                parziale.pop()

