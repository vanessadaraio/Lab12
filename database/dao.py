from database.DB_connect import DBConnect

class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    # TODO
    @staticmethod
    def get_rotte_anno(anno):
        conn=DBConnect.get_connection()

        if conn is None:
            return []

        result=[]

        try:

            cursor=conn.cursor(dictionary=True)

            #recuperiamo tutte le rotte aperte fino all'anno inserito dall'utente
            query="""SELECT * 
               FROM rotta  
               WHERE anno <= %s"""

            cursor.execute(query,(anno,))

            for row in cursor:
                result.append(row)

            cursor.close()

        except Exception as e:
            print(f'errore durante il recupero delle rotte {e}')
        finally:
            conn.close()

        return result

    @staticmethod
    def get_all_magazzini():
        conn=DBConnect.get_connection()

        if conn is None:
            return []

        result=[]

        try:

            cursor=conn.cursor(dictionary=True)


            query="""SELECT * 
               FROM  magazzino """

            cursor.execute(query)

            for row in cursor:
                result.append(row)

            cursor.close()

        except Exception as e:
            print(f'errore durante il recupero  dei magazzini {e}')
        finally:
            conn.close()

        return result