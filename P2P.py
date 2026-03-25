# nodo_p2p_mejorado.py
import socket
import threading
import uuid

# Lista de peers conocidos
peers = [("localhost", 8001), ("localhost", 8002)]

# Para evitar duplicados
mensajes_vistos = set()

def listen(port):
    s = socket.socket()
    s.bind(("localhost", port))
    s.listen()

    print(f"Escuchando en puerto {port}")

    while True:
        conn, _ = s.accept()
        data = conn.recv(1024).decode()

        if data:
            msg_id, contenido = data.split("|", 1)

            if msg_id not in mensajes_vistos:
                mensajes_vistos.add(msg_id)

                print(f"[RECIBIDO] {contenido}")

                # Añadir cotilleo propio
                nuevo_contenido = contenido + f" -> (Nodo {port} dice: ¡yo también!)"

                # Reenviar a otros nodos
                broadcast(msg_id, nuevo_contenido, port)

        conn.close()


def send_message(target, msg):
    try:
        s = socket.socket()
        s.connect(target)
        s.send(msg.encode())
        s.close()
    except:
        pass  # Ignorar errores de conexión


def broadcast(msg_id, contenido, mi_puerto):
    mensaje = f"{msg_id}|{contenido}"

    for peer in peers:
        if peer[1] != mi_puerto:
            send_message(peer, mensaje)


if __name__ == "__main__":
    port = int(input("¿En qué puerto quieres escuchar? "))

    threading.Thread(target=listen, args=(port,), daemon=True).start()

    while True:
        mensaje = input("Escribe un mensaje (salvo 'exit'): ")

        if mensaje == "exit":
            break

        # Crear ID único para evitar duplicados
        msg_id = str(uuid.uuid4())
        mensajes_vistos.add(msg_id)

        contenido = f"(Nodo {port} inicia): {mensaje}"

        broadcast(msg_id, contenido, port)