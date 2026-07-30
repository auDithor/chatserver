import socket
import threading
import sys

SERVER_HOST = "192.168.50.10"   # IP de la VM Ubuntu (servidor)
SERVER_PORT = 5000               # Puerto TCP acordado por el grupo

conexion_activa = True


def recibir_mensajes(conn):
    """Hilo dedicado a escuchar mensajes entrantes del servidor."""
    global conexion_activa
    while conexion_activa:
        try:
            datos = conn.recv(1024)
            if not datos:
                print("\n[Info] El otro extremo cerró la conexión.")
                conexion_activa = False
                break
            mensaje = datos.decode("utf-8")
            print(f"\nServidor: {mensaje}\nCliente: ", end="", flush=True)
        except (ConnectionResetError, OSError):
            conexion_activa = False
            break


def enviar_mensajes(conn):
    """Hilo principal: lee lo que escribe el usuario y lo envía."""
    global conexion_activa
    while conexion_activa:
        try:
            mensaje = input("Cliente: ")
        except EOFError:
            break
        if not conexion_activa:
            break
        if mensaje.strip().lower() == "salir":
            conexion_activa = False
            break
        try:
            conn.sendall(mensaje.encode("utf-8"))
        except OSError:
            conexion_activa = False
            break


def main():
    global conexion_activa
    cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    print(f"[Cliente] Conectando a {SERVER_HOST}:{SERVER_PORT} ...")
    try:
        cliente.connect((SERVER_HOST, SERVER_PORT))
    except OSError as e:
        print(f"[Error] No se pudo conectar a {SERVER_HOST}:{SERVER_PORT} -> {e}")
        sys.exit(1)

    print("[Cliente] Conectado al servidor.")
    print("Escribe un mensaje y presiona Enter. Escribe 'salir' para terminar.\n")

    hilo_recepcion = threading.Thread(target=recibir_mensajes, args=(cliente,), daemon=True)
    hilo_recepcion.start()

    enviar_mensajes(cliente)

    conexion_activa = False
    cliente.close()
    print("\n[Cliente] Conexión cerrada.")


if _name_ == "_main_":
    main()