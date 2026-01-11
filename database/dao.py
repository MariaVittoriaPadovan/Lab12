from database.DB_connect import DBConnect
from model.connessione import Connessione
from model.rifugio import Rifugio


class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    # TODO

    @staticmethod
    def get_all_rifugi(year):
        """
        Restituisce tutti i rifugi presenti nella tabella come lista di OGGETTI Rifugio
        """
        conn = DBConnect.get_connection()
        rifugi = {}
        cursore = conn.cursor(dictionary=True)

        query = '''
                SELECT DISTINCT r.id, r.nome, r.localita, r.altitudine, r.capienza, r.aperto
                FROM rifugio r, connessione c
                WHERE c.anno <= %s and (r.id = c.id_rifugio1 or r.id = c.id_rifugio2)
                ORDER BY r.nome
                '''

        cursore.execute(query, (year,))

        for riga in cursore:
            if rifugi.get(riga['id']) is None:
                rifugi[riga['id']] = Rifugio(**riga)

        cursore.close()
        conn.close()

        return rifugi


    @staticmethod
    def get_connessioni(rifugi, year):
        """
        Restituisce tutte le connessioni con anno
        """
        conn = DBConnect.get_connection()
        connessioni = {}
        cursor = conn.cursor(dictionary=True)

        #mi importa la direzione per il grafo quindi uso LEAST e GREATEST
        query = """
                SELECT LEAST(id_rifugio1, id_rifugio2) AS r1, GREATEST(id_rifugio1, id_rifugio2) AS r2, distanza, difficolta, durata
                FROM connessione c
                WHERE c.anno <= %s
                """

        cursor.execute(query, (year,))

        for row in cursor:
            r1 = rifugi.get(row['r1'])
            r2 = rifugi.get(row['r2'])

            if r1 is not None and r2 is not None and (r1, r2) not in connessioni:
                connessioni[r1, r2] = Connessione(r1, r2, row["distanza"], row["difficolta"], row["durata"])

        cursor.close()
        conn.close()
        return connessioni
